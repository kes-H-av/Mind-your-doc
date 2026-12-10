const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, options)

  if (!response.ok) {
    let message = "Something went wrong"

    try {
      const body = await response.json()
      message = body.detail || body.message || message
    } catch {
      message = response.statusText || message
    }

    throw new Error(message)
  }

  return response.json()
}

export function getHealth() {
  return request("/api/health")
}

export function getDocuments() {
  return request("/api/documents")
}

export function uploadDocument(file) {
  const formData = new FormData()
  formData.append("file", file)

  return request("/api/documents/ingest", {
    method: "POST",
    body: formData,
  })
}

export function deleteDocument(documentName) {
  return request(`/api/documents/${encodeURIComponent(documentName)}`, {
    method: "DELETE",
  })
}

export function askQuestion(question, topK = 4) {
  return request("/api/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      question,
      top_k: topK,
    }),
  })
}
