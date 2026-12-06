from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from experiences.validators import FileSizeValidator


class FileSizeValidatorTests(SimpleTestCase):   # UNIT
    def test_file_over_limit_raises_validation_error(self):
        validator = FileSizeValidator(file_size=1)
        uploaded_file = SimpleUploadedFile('large.jpg,', b'x' * (1024 * 1024 + 1))

        with self.assertRaises(ValidationError):
            validator(uploaded_file)