from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .forms import QRForm, RegistrationForm
from .qr_utils import QRGenerator, QRGenerationError
import base64


@csrf_exempt
def index(request):

    qr_image = None
    error = None
    selected_format = 'PNG'


    if request.method == 'POST' and 'registration_submit' in request.POST:
        reg_form = RegistrationForm(request.POST)
        if reg_form.is_valid():
            reg_form.save()
            messages.success(request, 'Спасибо за ваш отклик! Ваши данные сохранены.')
            return redirect('/')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме обратной связи.')
    else:
        reg_form = RegistrationForm()


    if request.method == 'POST' and 'qr_submit' in request.POST:
        qr_form = QRForm(request.POST)
        if qr_form.is_valid():
            text = qr_form.cleaned_data['text']
            width = qr_form.cleaned_data['width']
            height = qr_form.cleaned_data['height']
            selected_format = qr_form.cleaned_data['format_type']
            preset_size = qr_form.cleaned_data.get('preset_size', '')
            aspect_ratio = qr_form.cleaned_data.get('aspect_ratio', 'free')


            if aspect_ratio != 'free':
                width, height = QRGenerator.apply_aspect_ratio(width, aspect_ratio)


            if preset_size:
                preset_sizes = QRGenerator.get_preset_sizes()
                if preset_size in preset_sizes:
                    width, height = preset_sizes[preset_size]

            try:

                buf = QRGenerator.generate_qr_code(text, selected_format, width, height)


                if selected_format in ['PNG', 'JPEG', 'BMP', 'TIFF']:
                    image_base64 = base64.b64encode(buf.getvalue()).decode('ascii')
                    qr_image = image_base64
                else:

                    qr_image = "vector_format"

            except QRGenerationError as e:
                error = str(e)
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме генерации QR-кода.')
    else:
        qr_form = QRForm()

    return render(request, 'qr_generator/index.html', {
        'reg_form': reg_form,
        'qr_form': qr_form,
        'qr_image': qr_image,
        'error': error,
        'selected_format': selected_format,
        'supported_formats': QRGenerator.get_supported_formats()
    })


@csrf_exempt
def download_qr(request):

    if request.method == 'POST':
        text = request.POST.get('text', '')
        format_type = request.POST.get('format_type', 'PNG')
        width = int(request.POST.get('width', 300))
        height = int(request.POST.get('height', 300))

        if text:
            try:
                buf = QRGenerator.generate_qr_code(text, format_type, width, height)
                mime_type = QRGenerator.get_mime_type(format_type)
                file_extension = QRGenerator.get_file_extension(format_type)

                response = HttpResponse(buf.getvalue(), content_type=mime_type)
                response['Content-Disposition'] = f'attachment; filename="qrcode_{width}x{height}.{file_extension}"'
                return response
            except Exception as e:
                return HttpResponse(f"Ошибка при генерации файла: {str(e)}", status=500)

    return HttpResponse(status=400)