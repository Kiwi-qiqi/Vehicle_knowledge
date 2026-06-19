import axios from 'axios'

const API_BASE = 'http://localhost:8000/api'

const client = axios.create({ baseURL: API_BASE })

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export const api = {
  auth: {
    login: (data: { username: string; password: string }) =>
      client.post('/auth/login', data),
    register: (data: { username: string; email: string; password: string }) =>
      client.post('/auth/register', data),
    me: () => client.get('/auth/me'),
  },
  kb: {
    upload: (file: File, tagIds: string) => {
      const form = new FormData()
      form.append('file', file)
      form.append('tag_ids', tagIds)
      return client.post('/kb/documents/upload', form)
    },
    listDocuments: () => client.get('/kb/documents'),
    deleteDocument: (id: number) => client.delete(`/kb/documents/${id}`),
    createTag: (data: FormData) => client.post('/kb/tags', data),
    listTags: () => client.get('/kb/tags'),
    deleteTag: (id: number) => client.delete(`/kb/tags/${id}`),
  },
  chat: {
    ask: (data: { question: string; conversation_id?: number }) =>
      client.post('/chat/ask', data),
    listConversations: () => client.get('/chat/conversations'),
    getMessages: (convId: number) =>
      client.get(`/chat/conversations/${convId}/messages`),
    deleteConversation: (convId: number) =>
      client.delete(`/chat/conversations/${convId}`),
  },
  review: {
    review: (file: File) => {
      const form = new FormData()
      form.append('file', file)
      return client.post('/review/review', form)
    },
    listReports: () => client.get('/review/reports'),
  },
}

export default client