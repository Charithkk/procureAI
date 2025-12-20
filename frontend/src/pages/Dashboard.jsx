import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { tenderAPI } from '../services/api';

export default function Dashboard() {
    const [stats, setStats] = useState({
        total_tenders: 0,
        open_tenders: 0,
        closed_tenders: 0,
        departments: 0,
    });
    const [recentLogs, setRecentLogs] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadDashboardData();
    }, []);

    const loadDashboardData = async () => {
        try {
            const [statsResponse, logsResponse] = await Promise.all([
                tenderAPI.getStats(),
                tenderAPI.getScraperLogs(5),
            ]);

            setStats(statsResponse.data);
            setRecentLogs(logsResponse.data);
        } catch (error) {
            console.error('Error loading dashboard:', error);
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString) => {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleString('en-IN', {
            day: '2-digit',
            month: 'short',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    if (loading) {
        return (
            <div className="flex justify-center items-center h-64">
                <div className="loading-spinner"></div>
            </div>
        );
    }

    const kpiCards = [
        {
            title: 'Total Tenders',
            value: stats.total_tenders,
            icon: '📋',
            color: 'from-primary-500 to-primary-600',
            textColor: 'text-primary-600',
        },
        {
            title: 'Open Tenders',
            value: stats.open_tenders,
            icon: '🟢',
            color: 'from-green-500 to-green-600',
            textColor: 'text-green-600',
        },
        {
            title: 'Closed Tenders',
            value: stats.closed_tenders,
            icon: '🔴',
            color: 'from-red-500 to-red-600',
            textColor: 'text-red-600',
        },
        {
            title: 'Departments',
            value: stats.departments,
            icon: '🏛️',
            color: 'from-blue-500 to-blue-600',
            textColor: 'text-blue-600',
        },
    ];

    return (
        <div className="space-y-6">
            {/* Welcome Header */}
            <div>
                <h1 className="text-2xl font-bold text-primary-900">Welcome to Telangana Tender Portal</h1>
                <p className="text-gray-600 mt-1">Automated tender information from eProcurement portal</p>
            </div>

            {/* KPI Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {kpiCards.map((card, index) => (
                    <div
                        key={index}
                        className="card card-hover p-6 animate-slide-up"
                        style={{ animationDelay: `${index * 0.1}s` }}
                    >
                        <div className="flex items-center justify-between mb-4">
                            <div className={`text-4xl bg-gradient-to-br ${card.color} w-14 h-14 rounded-xl flex items-center justify-center shadow-lg`}>
                                <span className="text-2xl">{card.icon}</span>
                            </div>
                        </div>
                        <h3 className="text-gray-600 text-sm font-medium mb-1">{card.title}</h3>
                        <p className={`text-4xl font-bold ${card.textColor}`}>{card.value}</p>
                    </div>
                ))}
            </div>

            <div className="grid lg:grid-cols-3 gap-6">
                {/* System Info */}
                <div className="lg:col-span-2 card p-6">
                    <h2 className="text-xl font-bold mb-4 text-primary-900">System Information</h2>

                    <div className="space-y-4">
                        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                            <h3 className="font-semibold text-blue-900 mb-2">🤖 Automatic Scraping</h3>
                            <p className="text-sm text-blue-800">
                                The system automatically scrapes the Telangana eProcurement portal every <strong>6 hours</strong>
                                to keep tender information up-to-date.
                            </p>
                        </div>

                        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                            <h3 className="font-semibold text-green-900 mb-2">📄 Data Source</h3>
                            <p className="text-sm text-green-800">
                                All tender data is sourced from:{' '}
                                <a
                                    href="https://tender.telangana.gov.in/"
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="underline font-semibold"
                                >
                                    https://tender.telangana.gov.in/
                                </a>
                            </p>
                        </div>

                        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                            <h3 className="font-semibold text-yellow-900 mb-2">⚠️ Disclaimer</h3>
                            <p className="text-sm text-yellow-800">
                                This portal displays reference information only. For official tender details and bid submission,
                                please visit the official Telangana eProcurement portal.
                            </p>
                        </div>
                    </div>

                    <div className="mt-6">
                        <Link to="/tenders" className="btn btn-primary w-full">
                            View All Tenders →
                        </Link>
                    </div>
                </div>

                {/* Recent Scraper Activity */}
                <div className="card p-6">
                    <h2 className="text-xl font-bold mb-4 text-primary-900">Recent Activity</h2>
                    <div className="space-y-3">
                        {recentLogs.length === 0 ? (
                            <p className="text-gray-500 text-sm text-center py-4">No scraping activity yet</p>
                        ) : (
                            recentLogs.map((log) => (
                                <div key={log.id} className="pb-3 border-b border-gray-100 last:border-0">
                                    <div className="flex items-center justify-between mb-1">
                                        <span className={`badge text-xs ${log.status === 'SUCCESS' ? 'badge-success' : 'badge-danger'
                                            }`}>
                                            {log.status}
                                        </span>
                                        <span className="text-xs text-gray-500">{formatDate(log.scrape_time)}</span>
                                    </div>
                                    <div className="text-xs text-gray-700 mt-2 grid grid-cols-2 gap-2">
                                        <div>Found: <strong>{log.tenders_found}</strong></div>
                                        <div>Added: <strong className="text-green-600">{log.tenders_added}</strong></div>
                                        <div>Updated: <strong className="text-blue-600">{log.tenders_updated}</strong></div>
                                        <div>Closed: <strong className="text-red-600">{log.tenders_closed}</strong></div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
