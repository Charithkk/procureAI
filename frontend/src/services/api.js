import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Tender API
export const tenderAPI = {
    // Get all tenders with optional filters
    getTenders: (params = {}) => api.get('/api/tenders', { params }),

    // Get tender by ID
    getTenderById: (id) => api.get(`/api/tenders/${id}`),

    // Get tender by official tender ID
    getTenderByOfficialId: (tenderId) => api.get(`/api/tenders/by-tender-id/${tenderId}`),

    // Trigger manual scrape
    triggerScrape: () => api.post('/api/tenders/scrape-now'),

    // Get statistics
    getStats: () => api.get('/api/tenders/stats/summary'),

    // Get scraper logs
    getScraperLogs: (limit = 10) => api.get('/api/tenders/scraper/logs', { params: { limit } }),

    // Compliance
    getCompliance: (id) => api.get(`/api/tenders/${id}/compliance`),
    evaluateTender: (id) => api.post(`/api/tenders/${id}/evaluate`),

    // Bids
    getTenderBids: (tenderId) => api.get(`/api/bids/tender/${tenderId}`),
    evaluateBids: (tenderId) => api.post(`/api/bids/evaluate/${tenderId}`),
    resetBidEvaluations: (tenderId) => api.post(`/api/bids/reset/${tenderId}`),
    createBid: (bidData) => api.post('/api/bids', bidData),
    shareEvaluationEmail: (tenderId) => api.post(`/api/bids/share-evaluation/${tenderId}`),
};

// Chat API
export const chatAPI = {
    // Send query to chatbot
    query: (question) => api.post('/api/chat/query', { question }),

    // Get suggested questions
    getSuggestions: () => api.get('/api/chat/suggestions'),

    // Get vector DB stats
    getStats: () => api.get('/api/chat/stats'),
};

export default api;