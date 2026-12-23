const API_URL = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, "");

export async function recognizeFace(imageBlob) {
  if (!(imageBlob instanceof Blob) || imageBlob.size === 0) {
    throw new TypeError("A non-empty captured image is required.");
  }

  if (!API_URL) {
    return { status: "unconfigured" };
  }

  const formData = new FormData();
  formData.append("image", imageBlob, "face-capture.jpg");

  const response = await fetch(`${API_URL}/recognize`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`Recognition service returned HTTP ${response.status}.`);
  }

  let payload;
  try {
    payload = await response.json();
  } catch {
    throw new Error("Recognition service returned an invalid JSON response.");
  }

  if (
    typeof payload?.success !== "boolean" ||
    typeof payload?.recognized !== "boolean" ||
    payload.success !== true ||
    (payload.recognized && (payload.success !== true || typeof payload.identity !== "string" || !payload.identity.trim())) ||
    (payload.confidence !== undefined &&
      (typeof payload.confidence !== "number" ||
        !Number.isFinite(payload.confidence) ||
        payload.confidence < 0 ||
        payload.confidence > 1))
  ) {
    throw new Error("Recognition service returned data that does not match the expected response contract.");
  }

  return {
    status: "response",
    recognized: payload.recognized,
    ...(payload.recognized ? { identity: payload.identity.trim() } : {}),
    ...(payload.confidence !== undefined ? { confidence: payload.confidence } : {}),
  };
}
