import io
import qrcode
from PIL import Image
import svgwrite
from reportlab.graphics import renderPDF, renderPS
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.lib.units import mm
import base64
import math
import re


class QRGenerationError(Exception):

    pass


class QRGenerator:
    @staticmethod
    def generate_qr_code(text: str, format_type: str = 'PNG', width: int = 300, height: int = 300) -> io.BytesIO:

        try:
            format_type = format_type.upper()


            if width < 50 or height < 50:
                raise QRGenerationError("Минимальный размер - 50 пикселей")
            if width > 5000 or height > 5000:
                raise QRGenerationError("Максимальный размер - 5000 пикселей")

            if format_type in ['SVG', 'PDF', 'EPS']:
                return QRGenerator._generate_vector_qr(text, format_type, width, height)
            else:
                return QRGenerator._generate_raster_qr(text, format_type, width, height)

        except Exception as e:
            if isinstance(e, QRGenerationError):
                raise e
            raise QRGenerationError(f"Ошибка при генерации QR-кода: {str(e)}")

    @staticmethod
    def _generate_raster_qr(text: str, format_type: str, width: int, height: int) -> io.BytesIO:

        qr_version = 1
        border = 4
        qr_size_modules = 21 + (border * 2)


        box_size_width = max(1, width // qr_size_modules)
        box_size_height = max(1, height // qr_size_modules)


        box_size = min(box_size_width, box_size_height)

        qr = qrcode.QRCode(
            version=qr_version,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=box_size,
            border=border,
        )
        qr.add_data(text)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")


        if format_type in ['JPEG', 'BMP']:
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, 'white')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background


        img = img.resize((width, height), Image.Resampling.LANCZOS)

        buf = io.BytesIO()
        img.save(buf, format=format_type)
        buf.seek(0)
        return buf

    @staticmethod
    def _generate_vector_qr(text: str, format_type: str, width: int, height: int) -> io.BytesIO:
        if format_type == 'SVG':
            return QRGenerator._generate_svg_qr(text, width, height)
        elif format_type in ['PDF', 'EPS']:
            return QRGenerator._generate_pdf_eps_qr(text, format_type, width, height)
        else:
            raise QRGenerationError(f"Неподдерживаемый векторный формат: {format_type}")

    @staticmethod
    def _generate_svg_qr(text: str, width: int, height: int) -> io.BytesIO:

        try:

            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=1,
                border=0,
            )
            qr.add_data(text)
            qr.make(fit=True)


            matrix = qr.get_matrix()
            rows = len(matrix)
            cols = len(matrix[0]) if rows > 0 else 0

            if rows == 0 or cols == 0:
                raise QRGenerationError("Не удалось создать матрицу QR-кода")


            border_size = 4
            total_rows = rows + 2 * border_size
            total_cols = cols + 2 * border_size

            module_width = width / total_cols
            module_height = height / total_rows


            dwg = svgwrite.Drawing(size=(f"{width}px", f"{height}px"))


            dwg.add(dwg.rect(insert=(0, 0), size=('100%', '100%'), fill='white'))


            for i in range(rows):
                for j in range(cols):
                    if matrix[i][j]:
                        x = (j + border_size) * module_width
                        y = (i + border_size) * module_height
                        dwg.add(dwg.rect(
                            insert=(x, y),
                            size=(module_width, module_height),
                            fill='black'
                        ))


            buf = io.BytesIO()
            dwg.write(buf)
            buf.seek(0)
            return buf

        except Exception as e:

            return QRGenerator._generate_svg_qr_fallback(text, width, height)

    @staticmethod
    def _generate_svg_qr_fallback(text: str, width: int, height: int) -> io.BytesIO:

        try:

            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(text)
            qr.make(fit=True)


            factory = qrcode.image.svg.SvgPathImage

            img = qr.make_image(image_factory=factory)


            buf = io.BytesIO()
            img.save(buf)
            svg_content = buf.getvalue().decode('utf-8')


            import re
            svg_content = re.sub(r'width="[^"]*"', f'width="{width}"', svg_content)
            svg_content = re.sub(r'height="[^"]*"', f'height="{height}"', svg_content)

            buf = io.BytesIO()
            buf.write(svg_content.encode('utf-8'))
            buf.seek(0)
            return buf

        except Exception as e:
            raise QRGenerationError(f"Ошибка при генерации SVG: {str(e)}")

    @staticmethod
    def _generate_pdf_eps_qr(text: str, format_type: str, width: int, height: int) -> io.BytesIO:

        try:
            buf = io.BytesIO()


            qr_code = QrCodeWidget(text)


            d = Drawing(width * 0.75, height * 0.75)


            d.add(qr_code)

            if format_type == 'PDF':
                renderPDF.drawToFile(d, buf, fmt='PDF')
            else:  # EPS
                renderPS.drawToFile(d, buf, fmt='EPS')

            buf.seek(0)
            return buf

        except Exception as e:
            raise QRGenerationError(f"Ошибка при генерации {format_type}: {str(e)}")


    @staticmethod
    def generate_qr_to_file(text: str, filename: str, format_type: str = 'PNG', width: int = 300,
                            height: int = 300) -> None:

        buf = QRGenerator.generate_qr_code(text, format_type, width, height)
        with open(filename, 'wb') as f:
            f.write(buf.getvalue())

    @staticmethod
    def get_supported_formats():

        return {
            'PNG': 'PNG (Растровый)',
            'JPEG': 'JPEG (Растровый)',
            'BMP': 'BMP (Растровый)',
            'TIFF': 'TIFF (Растровый)',
            'PDF': 'PDF (Векторный)',
            'EPS': 'EPS (Векторный)'
        }

    @staticmethod
    def get_mime_type(format_type: str) -> str:

        mime_types = {
            'PNG': 'image/png',
            'JPEG': 'image/jpeg',
            'BMP': 'image/bmp',
            'TIFF': 'image/tiff',
            'PDF': 'application/pdf',
            'EPS': 'application/postscript'
        }
        return mime_types.get(format_type, 'image/png')

    @staticmethod
    def get_file_extension(format_type: str) -> str:

        extensions = {
            'PNG': 'png',
            'JPEG': 'jpg',
            'BMP': 'bmp',
            'TIFF': 'tiff',
            'PDF': 'pdf',
            'EPS': 'eps'
        }
        return extensions.get(format_type, 'png')

    @staticmethod
    def get_preset_sizes():

        return {
            'square_200': (200, 200),
            'square_300': (300, 300),
            'square_500': (500, 500),
            'rectangle_300x150': (300, 150),
            'rectangle_400x200': (400, 200),
            'rectangle_600x300': (600, 300),
            'wide_800x200': (800, 200),
            'instagram_1080x1080': (1080, 1080),
        }

    @staticmethod
    def apply_aspect_ratio(width: int, aspect_ratio: str):
        ratios = {
            'square': (1, 1),
            'wide': (16, 9),
            'portrait': (9, 16),
        }

        if aspect_ratio in ratios:
            ratio_w, ratio_h = ratios[aspect_ratio]
            height = int(width * ratio_h / ratio_w)
            return width, height

        return width, width