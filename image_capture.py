from pyscript import document
from pyscript.media import Device, list_devices


# Automatically start the camera
async def start_camera():

    status = document.getElementById("camera-status")

    try:

        stream = await Device.request_stream(video=True)

        video = document.getElementById("my-video")

        video.width = 400
        video.height = 300
        video.srcObject = stream

        status.textContent = "Camera ready!"

        # Display available devices in the console
        devices = await list_devices()

        for device in devices:
            print(f"{device.kind}: {device.label}")

        print("Camera ready!")

    except Exception as e:

        status.textContent = f"Camera error: {e}"

        print(f"Error accessing camera: {e}")


await start_camera()
