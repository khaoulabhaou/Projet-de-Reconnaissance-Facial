const FACE_ASPECT_RATIO = 92 / 112;

export async function capturePortraitFrame(video) {
  if (!video?.videoWidth || !video?.videoHeight) {
    throw new Error("The camera is still starting. Wait for the live preview, then capture again.");
  }

  const sourceWidth = video.videoWidth;
  const sourceHeight = video.videoHeight;
  let cropWidth = sourceWidth;
  let cropHeight = sourceHeight;

  if (sourceWidth / sourceHeight > FACE_ASPECT_RATIO) {
    cropWidth = Math.round(sourceHeight * FACE_ASPECT_RATIO);
  } else {
    cropHeight = Math.round(sourceWidth / FACE_ASPECT_RATIO);
  }

  if (cropWidth < 92 || cropHeight < 112) {
    throw new Error("The camera resolution is too low for a face capture. Try a higher-resolution camera.");
  }

  const canvas = document.createElement("canvas");
  canvas.width = cropWidth;
  canvas.height = cropHeight;
  const context = canvas.getContext("2d");
  if (!context) {
    throw new Error("This browser could not prepare the captured image. Try another browser.");
  }

  const sourceX = Math.floor((sourceWidth - cropWidth) / 2);
  const sourceY = Math.floor((sourceHeight - cropHeight) / 2);
  context.drawImage(video, sourceX, sourceY, cropWidth, cropHeight, 0, 0, cropWidth, cropHeight);

  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) => {
        if (blob) {
          resolve(blob);
        } else {
          reject(new Error("The captured frame could not be converted to an image. Please try again."));
        }
      },
      "image/jpeg",
      0.92,
    );
  });
}
