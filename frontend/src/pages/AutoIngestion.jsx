import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function AutoIngestion() {
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [sources, setSources] = useState([]);
    const [activeTab, setActiveTab] = useState('email'); // email, scraping

    useEffect(() => {
        loadSources();
    }, []);

    const loadSources = async () => {
        try {
            const response = await axios.get(`${API_URL}/api/auto-ingestion/sources`);
            setSources(response.data.sources);
        } catch (error) {
            console.error('Error loading sources:', error);
        }
    };

    const scanEmails = async () => {
        setLoading(true);
        setResult(null);

        try {
            const response = await axios.post(`${API_URL}/api/auto-ingestion/scan-emails`);
            setResult(response.data);
        } catch (error) {
            setResult({
                status: 'error',
                message: error.response?.data?.detail || 'Failed to scan emails'
            });
        } finally {
            setLoading(false);
        }
    };

    const scrapePortals = async () => {
        setLoading(true);
        setResult(null);

        try {
            const response = await axios.post(`${API_URL}/api/auto-ingestion/scrape-portals?max_per_portal=5`);
            setResult(response.data);
        } catch (error) {
            setResult({
                status: 'error',
                message: error.response?.data?.detail || 'Failed to scrape portals'
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            {/* Page Header */}
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Automated Tender Ingestion</h1>
                <p className="text-gray-600 mt-1">Automatically import tenders from emails and government portals</p>
            </div>

            {/* Ingestion Sources Status */}
            <div className="grid md:grid-cols-3 gap-4">
                {sources.map((source, index) => (
                    <div key={index} className="card p-4">
                        <div className="flex items-center justify-between mb-2">
                            <h3 className="font-semibold text-gray-900">{source.name}</h3>
                            <span className={`badge text-xs ${source.enabled ? 'badge-success' : 'badge-warning'}`}>
                                {source.status}
                            </span>
                        </div>
                        <p className="text-sm text-gray-600">{source.description}</p>
                    </div>
                ))}
            </div>

            {/* Tabs */}
            <div className="card">
                <div className="border-b border-gray-200">
                    <div className="flex space-x-1 p-1">
                        <button
                            onClick={() => setActiveTab('email')}
                            className={`flex-1 py-3 px-4 text-center font-medium rounded-t-lg transition-all ${activeTab === 'email'
                                    ? 'bg-white text-primary-700 border-b-2 border-primary-600'
                                    : 'text-gray-600 hover:bg-gray-50'
                                }`}
                        >
                            📧 Email Ingestion
                        </button>
                        <button
                            onClick={() => setActiveTab('scraping')}
                            className={`flex-1 py-3 px-4 text-center font-medium rounded-t-lg transition-all ${activeTab === 'scraping'
                                    ? 'bg-white text-primary-700 border-b-2 border-primary-600'
                                    : 'text-gray-600 hover:bg-gray-50'
                                }`}
                        >
                            🌐 Web Scraping
                        </button>
                    </div>
                </div>

                <div className="p-6">
                    {activeTab === 'email' ? (
                        <EmailIngestionTab loading={loading} onScan={scanEmails} result={result} />
                    ) : (
                        <WebScrapingTab loading={loading} onScrape={scrapePortals} result={result} />
                    )}
                </div>
            </div>
        </div>
    );
}

function EmailIngestionTab({ loading, onScan, result }) {
    return (
        <div className="space-y-4">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h3 className="font-semibold text-blue-900 mb-2">📧 Email Ingestion</h3>
                <p className="text-sm text-blue-800 mb-3">
                    Automatically scan your configured email inbox for tender documents sent as PDF attachments.
                </p>
                <ul className="list-disc list-inside text-sm text-blue-700 space-y-1">
                    <li>Monitors emails with keywords: tender, RFP, RFQ, bid, procurement</li>
                    <li>Extracts PDF attachments automatically</li>
                    <li>Uses Gemini AI to understand document content</li>
                    <li>Creates tender entries in the system</li>
                </ul>
            </div>

            <div className="text-center py-8">
                <button
                    onClick={onScan}
                    disabled={loading}
                    className="btn btn-primary px-8 py-3 text-lg"
                >
                    {loading ? (
                        <>
                            <span className="loading-spinner mr-2"></span>
                            Scanning Emails...
                        </>
                    ) : (
                        <>📥 Scan Email Inbox</>
                    )}
                </button>
                <p className="text-sm text-gray-500 mt-2">Click to check for new tender emails</p>
            </div>

            {result && <ResultDisplay result={result} />}
        </div>
    );
}

function WebScrapingTab({ loading, onScrape, result }) {
    return (
        <div className="space-y-4">
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <h3 className="font-semibold text-green-900 mb-2">🌐 Government Portal Scraping</h3>
                <p className="text-sm text-green-800 mb-3">
                    Automatically scrape the latest tender notices from government procurement portals.
                </p>
                <ul className="list-disc list-inside text-sm text-green-700 space-y-1">
                    <li>GeM (Government e-Marketplace) Portal</li>
                    <li>State e-Procurement Portals</li>
                    <li>Central Public Procurement Portal (CPPP)</li>
                    <li>Auto-updates tender list every hour</li>
                </ul>
            </div>

            <div className="text-center py-8">
                <button
                    onClick={onScrape}
                    disabled={loading}
                    className="btn btn-success px-8 py-3 text-lg"
                >
                    {loading ? (
                        <>
                            <span className="loading-spinner mr-2"></span>
                            Scraping Portals...
                        </>
                    ) : (
                        <>🔍 Scrape Government Portals</>
                    )}
                </button>
                <p className="text-sm text-gray-500 mt-2">Click to fetch latest tenders from portals</p>
            </div>

            {result && <ResultDisplay result={result} />}
        </div>
    );
}

function ResultDisplay({ result }) {
    if (!result) return null;

    const isSuccess = result.status === 'success';

    return (
        <div className={`border rounded-lg p-4 ${isSuccess ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'
            }`}>
            <div className="flex items-start space-x-3">
                <div className="text-2xl">{isSuccess ? '✅' : '❌'}</div>
                <div className="flex-1">
                    <h4 className={`font-semibold mb-2 ${isSuccess ? 'text-green-900' : 'text-red-900'}`}>
                        {isSuccess ? 'Import Successful' : 'Import Failed'}
                    </h4>
                    <p className={`text-sm mb-3 ${isSuccess ? 'text-green-800' : 'text-red-800'}`}>
                        {result.message}
                    </p>

                    {isSuccess && result.tenders_imported > 0 && (
                        <div className="grid grid-cols-2 gap-4 mt-4">
                            <div className="bg-white rounded p-3 border border-green-300">
                                <p className="text-xs text-gray-600">Tenders Found</p>
                                <p className="text-2xl font-bold text-green-700">{result.tenders_found || result.emails_found || 0}</p>
                            </div>
                            <div className="bg-white rounded p-3 border border-green-300">
                                <p className="text-xs text-gray-600">Tenders Imported</p>
                                <p className="text-2xl font-bold text-green-700">{result.tenders_imported}</p>
                            </div>
                        </div>
                    )}

                    {result.tenders && result.tenders.length > 0 && (
                        <div className="mt-4">
                            <h5 className="font-semibold text-green-900 mb-2">Imported Tenders:</h5>
                            <div className="space-y-2">
                                {result.tenders.map((tender, index) => (
                                    <div key={index} className="bg-white rounded p-3 border border-green-300">
                                        <p className="font-medium text-gray-900">{tender.tender_id}</p>
                                        <p className="text-sm text-gray-700">{tender.title}</p>
                                        <p className="text-xs text-gray-500">{tender.department} • {tender.source}</p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
