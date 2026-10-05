from pyscript import document, when
from pyscript.media import Device, list_devices

@when("click", "#start-btn")
async def start_camera(event):

    global stream
    status = document.getElementById("status")
    status.content = "Starting camera..."
    try:
        #requests video stream
        stream = await Device.request_stream(video=True)
        #display in video element
        video = document.getElementById("my-video")
        video.width = 400
        video.height = 300
        video.srcObject = stream
        #ask for other devices
        devices = await list_devices()
        for device in devices: print(f"{device.kind}: {device.label}")

        #update ui
        document.getElementById("start-btn").disabled = True
        document.getElementById("capture-btn").disabled = False
        status.content = "Camera ready! Click 'Capture Photo' to take a picture."
    except Exception as e:
        status.content = f"Error accessing camera: {e}"

@when("click", "#capture-btn")
def capture_photo(event):
    """
    Capture a still frame from the video stream and display it in the canvas.
    """
    print("YES!")
    video = document.getElementById("my-video")
    canvas = document.getElementById("photo")
    # Get the canvas 2D context.
    ctx = canvas.getContext("2d")
    # Draw the current video frame onto the canvas from the raw video element.
    ctx.drawImage(video, 0, 0, 400, 300)
    # Update status.
    status = document.getElementById("status")
    status.content = "Photo captured!"

@when("click", "#stop-btn")
def stop_camera(event):
    global stream
    status = document.getElementById("status")
    video = document.getElementById("my-video")
    canvas = document.getElementById("photo")
    ctx = canvas.getContext("2d")
    ctx.clearRect(0, 0, 400, 300)
    for track in stream.getTracks():
        track.stop()
        video.srcObject = None
        stream = None
    document.getElementById("start-btn").disabled = False
    document.getElementById("capture-btn").disabled = True
    status.content = "Camera stopped."