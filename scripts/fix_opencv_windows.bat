@echo off
echo Fixing OpenCV + NumPy for Illi...
pip uninstall opencv-python opencv-python-headless -y
pip install "numpy<2"
pip install opencv-python==4.8.1.78
pip install flask psutil pypdf
echo.
echo Done. Now run: python app.py
pause
