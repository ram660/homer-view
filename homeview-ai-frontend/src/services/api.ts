// API Service for connecting to ADK backend

const API_BASE_URL = 'http://localhost:8000/api/v1'

interface ProjectStartRequest {
  description: string
  images?: File[]
  project_type?: string
}

interface StreamMessage {
  type: 'agent_update' | 'state_update' | 'error' | 'complete'
  data: any
}

export class ADKAPIService {
  private eventSource: EventSource | null = null

  /**
   * Start a new project and stream responses
   */
  async startProject(
    request: ProjectStartRequest,
    onMessage: (message: StreamMessage) => void,
    onComplete: () => void,
    onError: (error: string) => void
  ): Promise<string> {
    try {
      // If images provided, upload them first
      let imageUrls: string[] = []
      if (request.images && request.images.length > 0) {
        imageUrls = await this.uploadImages(request.images)
      }

      // Start the ADK project with SSE streaming
      const formData = new FormData()
      formData.append('description', request.description)
      formData.append('project_type', request.project_type || 'renovation')
      imageUrls.forEach(url => formData.append('image_urls', url))

      const response = await fetch(`${API_BASE_URL}/adk/guide/start`, {
        method: 'POST',
        body: formData
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      const sessionId = data.session_id

      // Connect to SSE stream
      this.connectToStream(sessionId, onMessage, onComplete, onError)

      return sessionId
    } catch (error) {
      onError(error instanceof Error ? error.message : 'Unknown error')
      throw error
    }
  }

  /**
   * Connect to SSE stream for real-time updates
   */
  private connectToStream(
    sessionId: string,
    onMessage: (message: StreamMessage) => void,
    onComplete: () => void,
    onError: (error: string) => void
  ) {
    const eventSource = new EventSource(
      `${API_BASE_URL}/adk/sessions/${sessionId}/stream`
    )

    eventSource.onmessage = (event) => {
      try {
        const message: StreamMessage = JSON.parse(event.data)
        onMessage(message)

        if (message.type === 'complete') {
          eventSource.close()
          onComplete()
        }
      } catch (error) {
        console.error('Error parsing SSE message:', error)
      }
    }

    eventSource.onerror = (error) => {
      console.error('SSE error:', error)
      eventSource.close()
      onError('Connection lost')
    }

    this.eventSource = eventSource
  }

  /**
   * Upload images and get URLs
   */
  private async uploadImages(files: File[]): Promise<string[]> {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))

    const response = await fetch(`${API_BASE_URL}/upload/images`, {
      method: 'POST',
      body: formData
    })

    if (!response.ok) {
      throw new Error('Image upload failed')
    }

    const data = await response.json()
    return data.urls
  }

  /**
   * Get current session state
   */
  async getSessionState(sessionId: string): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/adk/sessions/${sessionId}`)
    if (!response.ok) {
      throw new Error('Failed to get session state')
    }
    return response.json()
  }

  /**
   * Disconnect SSE stream
   */
  disconnect() {
    if (this.eventSource) {
      this.eventSource.close()
      this.eventSource = null
    }
  }
}

export const adkAPI = new ADKAPIService()
