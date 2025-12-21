import { useState, useRef, useEffect } from 'react';
import 'boxicons/css/boxicons.min.css';
import { tenderAPI } from '../services/api';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function ChatbotWidget() {
    const [isOpen, setIsOpen] = useState(false);
    const [messages, setMessages] = useState([]);
    const [inputValue, setInputValue] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [uploadedFile, setUploadedFile] = useState(null);
    const [notification, setNotification] = useState({ show: false, message: '', type: '' });
    const messagesEndRef = useRef(null);
    const fileInputRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const suggestedQuestions = [
        "What tenders are closing this week?",
        "Show me road construction tenders",
        "Which departments have open tenders?",
        "Find PWD tenders",
    ];

    const handleSend = async () => {
        if (!inputValue.trim() && !uploadedFile) return;

        const userMessage = uploadedFile
            ? `📄 ${uploadedFile.name}: ${inputValue || 'Analyze this tender'}`
            : inputValue;

        // Add user message
        setMessages(prev => [...prev, {
            type: 'user',
            content: userMessage,
            timestamp: new Date()
        }]);

        setInputValue('');
        setIsLoading(true);

        try {
            if (uploadedFile) {
                // Handle file upload and query
                await handleFileUpload(inputValue || 'Tell me about this tender');
            } else {
                // Handle text query
                const response = await axios.post(`${API_URL}/api/chat/query`, {
                    question: inputValue
                });

                setMessages(prev => [...prev, {
                    type: 'bot',
                    content: response.data.answer,
                    tenders: response.data.tenders,
                    timestamp: new Date()
                }]);
            }
        } catch (error) {
            setMessages(prev => [...prev, {
                type: 'bot',
                content: 'Sorry, I encountered an error. Please try again.',
                timestamp: new Date()
            }]);
        } finally {
            setIsLoading(false);
            setUploadedFile(null);
        }
    };

    const handleFileUpload = async (query) => {
        const formData = new FormData();
        formData.append('file', uploadedFile);

        try {
            // Upload file first
            const uploadResponse = await axios.post(`${API_URL}/api/tenders/upload-and-analyze`, formData);

            // Then query about it
            const chatResponse = await axios.post(`${API_URL}/api/chat/query`, {
                question: `${query}. Reference tender: ${uploadResponse.data.tender_id}`
            });

            setMessages(prev => [...prev, {
                type: 'bot',
                content: chatResponse.data.answer,
                tenders: chatResponse.data.tenders,
                timestamp: new Date()
            }]);
        } catch (error) {
            setMessages(prev => [...prev, {
                type: 'bot',
                content: 'File uploaded successfully! You can now ask questions about all tenders.',
                timestamp: new Date()
            }]);
        }
    };

    const handleSuggestedQuestion = (question) => {
        setInputValue(question);
    };

    const handleFileSelect = (e) => {
        const file = e.target.files[0];
        if (file && file.type === 'application/pdf') {
            setUploadedFile(file);
        } else {
            setNotification({ show: true, message: 'Please upload a PDF file', type: 'error' });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 3000);
        }
    };

    return (
        <>
            {/* Notification Toast */}
            {notification.show && (
                <div className={`fixed top-4 right-4 z-50 max-w-md rounded-xl shadow-lg p-4 border-2 ${
                    notification.type === 'success' 
                        ? 'bg-[#E8EDE0] border-[#7A8C5D] text-[#4D5E31]' 
                        : 'bg-red-50 border-red-400 text-red-800'
                }`}>
                    <div className="flex items-center space-x-3">
                        <i className={`bx ${notification.type === 'success' ? 'bx-check-circle' : 'bx-error-circle'} text-2xl`}></i>
                        <p className="font-semibold">{notification.message}</p>
                        <button 
                            onClick={() => setNotification({ show: false, message: '', type: '' })}
                            className="ml-auto"
                        >
                            <i className='bx bx-x text-xl'></i>
                        </button>
                    </div>
                </div>
            )}
            {/* Chatbot Toggle Button */}
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="fixed bottom-6 right-6 w-16 h-16 bg-gradient-to-br from-primary-600 to-primary-700 text-white rounded-full shadow-2xl hover:scale-110 transition-transform duration-300 z-50 flex items-center justify-center"
                title="Open Tender Assistant"
            >
                {isOpen ? (
                    <i className='bx bx-x text-3xl'></i>
                ) : (
                    <i className='bx bx-bot text-3xl'></i>
                )}
            </button>

            {/* Chatbot Modal - Centered Frame */}
            {isOpen && (
                <>
                    {/* Backdrop */}
                    <div
                        className="fixed inset-0 bg-black bg-opacity-50 z-40 transition-opacity"
                        onClick={() => setIsOpen(false)}
                    ></div>

                    {/* Centered Chatbot Frame */}
                    <div className="fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-[600px] h-[700px] bg-white rounded-2xl shadow-2xl z-50 flex flex-col overflow-hidden border border-gray-200 animate-scale-in">
                        {/* Header */}
                        <div className="bg-gradient-to-r from-primary-600 to-primary-700 text-white p-5 flex items-center justify-between">
                            <div className="flex items-center space-x-3">
                                <div className="w-12 h-12 bg-white/20 rounded-full flex items-center justify-center">
                                    <i className='bx bx-bot text-3xl'></i>
                                </div>
                                <div>
                                    <h3 className="font-bold text-lg">Tender Assistant</h3>
                                    <p className="text-sm text-primary-100">Ask me anything about tenders</p>
                                </div>
                            </div>
                            <button
                                onClick={() => setIsOpen(false)}
                                className="hover:bg-white/10 rounded-lg p-2 transition-colors"
                            >
                                <i className='bx bx-x text-3xl'></i>
                            </button>
                        </div>

                        {/* Messages */}
                        <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
                            {messages.length === 0 && (
                                <div className="text-center py-8">
                                    <i className='bx bx-message-dots text-6xl text-gray-300'></i>
                                    <p className="text-gray-500 mt-4 text-sm">Start by asking a question or uploading a tender</p>

                                    {/* Suggested Questions */}
                                    <div className="mt-6 space-y-2">
                                        <p className="text-xs text-gray-600 font-semibold">Suggested Questions:</p>
                                        {suggestedQuestions.map((q, idx) => (
                                            <button
                                                key={idx}
                                                onClick={() => handleSuggestedQuestion(q)}
                                                className="block w-full text-left px-3 py-2 bg-white rounded-lg text-sm text-gray-700 hover:bg-primary-50 hover:text-primary-700 transition-colors border border-gray-200"
                                            >
                                                <i className='bx bx-right-arrow-alt'></i> {q}
                                            </button>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {messages.map((msg, idx) => (
                                <div key={idx} className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                                    <div className={`max-w-[80%] rounded-2xl px-4 py-2 ${msg.type === 'user'
                                        ? 'bg-primary-600 text-white'
                                        : 'bg-white text-gray-800 border border-gray-200'
                                        }`}>
                                        <p className="text-sm whitespace-pre-wrap">{msg.content}</p>

                                        {/* Tender Cards */}
                                        {msg.tenders && msg.tenders.length > 0 && (
                                            <div className="mt-3 space-y-2">
                                                {msg.tenders.slice(0, 3).map((tender, tidx) => (
                                                    <div key={tidx} className="bg-gray-50 rounded-lg p-3 border border-gray-200">
                                                        <p className="font-semibold text-xs text-primary-700">{tender.official_tender_id}</p>
                                                        <p className="text-sm font-medium mt-1">{tender.title}</p>
                                                        <p className="text-xs text-gray-600 mt-1">{tender.department}</p>
                                                        <a
                                                            href={`/tenders/${tender.tender_id}`}
                                                            className="text-xs text-primary-600 hover:text-primary-700 mt-2 inline-block"
                                                        >
                                                            View Details <i className='bx bx-right-arrow-alt'></i>
                                                        </a>
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ))}

                            {isLoading && (
                                <div className="flex justify-start">
                                    <div className="bg-white rounded-2xl px-4 py-3 border border-gray-200">
                                        <div className="flex space-x-2">
                                            <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce"></div>
                                            <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                                            <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                                        </div>
                                    </div>
                                </div>
                            )}

                            <div ref={messagesEndRef} />
                        </div>

                        {/* File Upload Preview */}
                        {uploadedFile && (
                            <div className="px-4 py-2 bg-blue-50 border-t border-blue-200 flex items-center justify-between">
                                <div className="flex items-center space-x-2">
                                    <i className='bx bxs-file-pdf text-red-500 text-xl'></i>
                                    <span className="text-sm text-gray-700">{uploadedFile.name}</span>
                                </div>
                                <button
                                    onClick={() => setUploadedFile(null)}
                                    className="text-gray-500 hover:text-red-500"
                                >
                                    <i className='bx bx-x text-xl'></i>
                                </button>
                            </div>
                        )}

                        {/* Input */}
                        <div className="p-4 bg-white border-t border-gray-200">
                            <div className="flex space-x-2">
                                {/* Upload Button */}
                                <button
                                    onClick={() => fileInputRef.current?.click()}
                                    className="p-3 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
                                    title="Upload Tender PDF"
                                >
                                    <i className='bx bx-upload text-xl text-gray-600'></i>
                                </button>
                                <input
                                    ref={fileInputRef}
                                    type="file"
                                    accept=".pdf"
                                    onChange={handleFileSelect}
                                    className="hidden"
                                />

                                {/* Text Input */}
                                <input
                                    type="text"
                                    value={inputValue}
                                    onChange={(e) => setInputValue(e.target.value)}
                                    onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                                    placeholder={uploadedFile ? "Ask about this tender..." : "Ask about tenders..."}
                                    className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                                />

                                {/* Send Button */}
                                <button
                                    onClick={handleSend}
                                    disabled={!inputValue.trim() && !uploadedFile}
                                    className="px-4 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                                >
                                    <i className='bx bx-send text-xl'></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </>
            )}
        </>
    );
}
