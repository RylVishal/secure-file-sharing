from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from datetime import timedelta

from pypdf import PdfReader

from .models import StoredFile, AuditLog, SharedFile
from .scanner import scan_content
from .s3_utils import upload_to_s3, download_from_s3
from .encryption import encrypt_data, decrypt_data


# ======================
# DASHBOARD
# ======================
@login_required
def dashboard(request):
    files = StoredFile.objects.filter(owner=request.user)
    return render(request, "dashboard.html", {"files": files})


# ======================
# UPLOAD FILE
# ======================
@login_required
def upload_file(request):
    if request.method != "POST":
        return render(request, "upload.html")

    uploaded_file = request.FILES["file"]
    file_bytes = uploaded_file.read()

    # Extract text for scanning
    text = ""
    if uploaded_file.name.lower().endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            text += page.extract_text() or ""
    else:
        text = file_bytes.decode(errors="ignore")

    level, detected = scan_content(text)

    # Encrypt + upload
    encrypted_bytes = encrypt_data(file_bytes)
    s3_key = f"{request.user.id}/{uploaded_file.name}"
    upload_to_s3(encrypted_bytes, s3_key)

    stored_file = StoredFile.objects.create(
        owner=request.user,
        s3_key=s3_key,
        sensitivity=level
    )

    AuditLog.objects.create(
        user=request.user,
        file=stored_file,
        action="UPLOAD",
        details=f"Sensitivity: {level}"
    )

    AuditLog.objects.create(
        user=request.user,
        file=stored_file,
        action="SCAN",
        details=", ".join(detected)
    )

    return render(request, "result.html", {
        "level": level,
        "detected": detected
    })


# ======================
# SHARE FILE (TOKEN LINK)
# ======================
@login_required
def share_file(request, file_id):
    stored_file = get_object_or_404(
        StoredFile,
        id=file_id,
        owner=request.user
    )

    if stored_file.sensitivity == "HIGH":
        AuditLog.objects.create(
            user=request.user,
            file=stored_file,
            action="BLOCKED",
            details="Attempted to share HIGH sensitivity file"
        )
        return HttpResponse("High-risk files cannot be shared.", status=403)

    shared = SharedFile.objects.create(
        file=stored_file,
        shared_by=request.user,
        expires_at=timezone.now() + timedelta(hours=24)
    )

    AuditLog.objects.create(
        user=request.user,
        file=stored_file,
        action="SHARE_ATTEMPT",
        details="Share link generated"
    )

    share_url = request.build_absolute_uri(
        f"/shared/{shared.token}/"
    )

    return HttpResponse(f"Share link (valid 24h): {share_url}")


# ======================
# ACCESS SHARED FILE (NO LOGIN)
# ======================
def access_shared_file(request, token):
    shared = get_object_or_404(
        SharedFile,
        token=token,
        is_active=True,
    )

    if shared.expires_at and timezone.now() > shared.expires_at:
        return HttpResponse("This link has expired.", status=403)

    encrypted_bytes = download_from_s3(shared.file.s3_key)
    decrypted_bytes = decrypt_data(encrypted_bytes)

    AuditLog.objects.create(
        user=shared.shared_by,
        file=shared.file,
        action="SHARED_DOWNLOAD",
        details="File accessed via share link",
    )

    response = HttpResponse(
        decrypted_bytes,
        content_type="application/octet-stream",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="{shared.file.s3_key.split("/")[-1]}"'
    )
    return response


# ======================
# DOWNLOAD (OWNER ONLY)
# ======================
@login_required
def download_file(request, file_id):
    stored_file = get_object_or_404(
        StoredFile,
        id=file_id,
        owner=request.user
    )

    encrypted_bytes = download_from_s3(stored_file.s3_key)
    decrypted_bytes = decrypt_data(encrypted_bytes)

    AuditLog.objects.create(
        user=request.user,
        file=stored_file,
        action="DOWNLOAD",
        details="File downloaded and decrypted"
    )

    response = HttpResponse(
        decrypted_bytes,
        content_type="application/octet-stream"
    )
    response["Content-Disposition"] = (
        f'attachment; filename="{stored_file.s3_key.split("/")[-1]}"'
    )

    return response
