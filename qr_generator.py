# qr_generator.py — Member 5's QR Code Module
import qrcode
import os

QR_FOLDER = 'qr_codes'

if not os.path.exists(QR_FOLDER):
    os.makedirs(QR_FOLDER)
    print(f'Created folder: {QR_FOLDER}')

def generate_qr(medicine_id):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(medicine_id)
    qr.make(fit=True)
    img = qr.make_image(fill_color='#1976d2', back_color='white')
    file_path = os.path.join(QR_FOLDER, f'{medicine_id}.png')
    img.save(file_path)
    print(f'QR code generated: {file_path}')
    return file_path

def get_qr_path(medicine_id):
    file_path = os.path.join(QR_FOLDER, f'{medicine_id}.png')
    if os.path.exists(file_path):
        return file_path
    return None

def qr_exists(medicine_id):
    return os.path.exists(os.path.join(QR_FOLDER, f'{medicine_id}.png'))

if __name__ == '__main__':
    path = generate_qr('MED-TEST1234')
    print(f'QR saved: {path}')
    print('Open qr_codes/MED-TEST1234.png and scan with phone!')