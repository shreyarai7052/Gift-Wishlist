import io
import sys
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.core.exceptions import ValidationError
from PIL import Image


MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_FORMATS = {'JPEG', 'JPG', 'PNG', 'WEBP', 'GIF'}


def validate_and_resize_image(uploaded_file, max_dimension=800):
    """
    Validate uploaded image size/format and resize large images in-memory
    before saving so both local storage and Cloudinary receive optimized files.
    """
    if not uploaded_file:
        return uploaded_file

    if getattr(uploaded_file, 'size', 0) > MAX_IMAGE_UPLOAD_BYTES:
        raise ValidationError("Image file size must be 5 MB or smaller.")

    try:
        uploaded_file.seek(0)
        img = Image.open(uploaded_file)
        img_format = (img.format or 'JPEG').upper()
        if img_format not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError("Please upload a valid JPG, PNG, WEBP, or GIF image.")
        img.verify()

        # Re-open after verify() to read pixel data
        uploaded_file.seek(0)
        img = Image.open(uploaded_file)
        if img.height > max_dimension or img.width > max_dimension:
            if img.mode in ('RGBA', 'P') and img_format == 'JPEG':
                img = img.convert('RGB')
            img.thumbnail((max_dimension, max_dimension))
            output = io.BytesIO()
            save_format = 'JPEG' if img_format == 'JPG' else img_format
            img.save(output, format=save_format, quality=85)
            output.seek(0)
            content_type = getattr(uploaded_file, 'content_type', f'image/{save_format.lower()}')
            return InMemoryUploadedFile(
                output,
                field_name=getattr(uploaded_file, 'field_name', 'image'),
                name=uploaded_file.name,
                content_type=content_type,
                size=sys.getsizeof(output),
                charset=None,
            )
        uploaded_file.seek(0)
        return uploaded_file
    except ValidationError:
        raise
    except Exception:
        raise ValidationError("Unable to process this image. Please upload a valid image file.")
