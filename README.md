# Robot Angklung Hand Detection

Sistem kontrol robot angklung menggunakan deteksi tangan dengan Computer Vision. Robot dapat memainkan 8 nada angklung berdasarkan jumlah jari yang dideteksi melalui kamera.

## Deskripsi

Proyek ini mengintegrasikan:

- **Hand Detection**: MediaPipe untuk mendeteksi dan menghitung jumlah jari
- **Arduino Control**: Mengontrol 8 relay untuk menggerakkan solenoid pemukul angklung
- **Serial Communication**: Komunikasi real-time antara PC dan Arduino

![Robot Angklung](alat.jpg)

## Hardware

- Arduino Uno
- 8 Channel Relay Module
- 8 Solenoid Actuator
- Webcam/Camera
- Power Supply

## Spesifikasi Pin

- Relay 1-8: Pin Digital 9, 8, 7, 6, 5, 4, 3, 2
- Serial Communication: 115200 baud

## Software Requirements

### PC

```
Python 3.x
OpenCV (cv2)
MediaPipe
PySerial
```

### Arduino

```
PlatformIO
Arduino Framework
```

## Instalasi

### Setup PC

```bash
pip install opencv-python mediapipe pyserial
```

### Setup Arduino

```bash
platformio run --target upload
```

## Cara Penggunaan

1. Upload program ke Arduino melalui PlatformIO
2. Hubungkan Arduino ke PC via USB
3. Jalankan script Python:

```bash
python pc_hand_control.py --port COM15 --baud 115200
```

### Parameter

- `--port`: Port serial Arduino (default: COM15)
- `--baud`: Baud rate (default: 115200)
- `--camera`: Index kamera (default: 0)
- `--threshold`: Stabilitas deteksi dalam frame (default: 7)

## Cara Kerja

1. Kamera mendeteksi tangan menggunakan MediaPipe
2. Sistem menghitung jumlah jari yang terangkat (0-8)
3. Jumlah jari dikirim ke Arduino via serial
4. Arduino mengaktifkan relay sesuai nomor jari
5. Relay menggerakkan solenoid untuk memukul angklung

## Mapping

- 0 jari: Stop/Tidak ada nada
- 1-8 jari: Memainkan nada angklung ke-1 sampai ke-8

## Workflow

![Workflow Robot Angklung](robotangklung-workflow.png)

## Author

Robotika - Semester 5
