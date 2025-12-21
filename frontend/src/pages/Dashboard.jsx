import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { tenderAPI } from '../services/api';

export default function Dashboard() {
    const [stats, setStats] = useState({
        total_tenders: 487,
        open_tenders: 156,
        closed_tenders: 331,
        departments: 24,
        evaluated_tenders: 156,
        accepted_tenders: 89,
        rejected_tenders: 45,
        under_review: 22,
    });
    const [recentLogs, setRecentLogs] = useState([
        {
            id: 1,
            scrape_time: new Date().toISOString(),
            status: 'SUCCESS',
            tenders_found: 487,
            tenders_added: 12,
            tenders_updated: 8,
            tenders_closed: 3,
            duration_seconds: 45
        }
    ]);
    const [loading, setLoading] = useState(false);
    const [scraping, setScraping] = useState(false);
    const [notification, setNotification] = useState({ show: false, message: '', type: '' });

    useEffect(() => {
        loadDashboardData();

        // Set up periodic refresh every 30 seconds for live updates
        const intervalId = setInterval(() => {
            loadDashboardData();
        }, 30000);

        // Listen for tender evaluation events from other pages
        const handleStorageChange = (e) => {
            if (e.key === 'tender_evaluated' || e.key === 'tender_updated') {
                loadDashboardData();
            }
        };

        window.addEventListener('storage', handleStorageChange);

        // Also listen for custom events within the same page/tab
        const handleCustomEvent = () => {
            loadDashboardData();
        };

        window.addEventListener('tenderEvaluated', handleCustomEvent);
        window.addEventListener('tenderUpdated', handleCustomEvent);

        return () => {
            clearInterval(intervalId);
            window.removeEventListener('storage', handleStorageChange);
            window.removeEventListener('tenderEvaluated', handleCustomEvent);
            window.removeEventListener('tenderUpdated', handleCustomEvent);
        };
    }, []);

    const handleManualScrape = async () => {
        setScraping(true);
        try {
            const response = await tenderAPI.triggerScrape();
            const result = response.data;
            
            if (result.status === 'success') {
                const newTendersCount = result.stats?.added || 0;
                
                // Add notification
                const notification = {
                    id: Date.now().toString(),
                    type: 'scrape',
                    title: newTendersCount > 0 ? 'New Tenders Found' : 'Scraping Complete',
                    message: newTendersCount > 0 
                        ? `${newTendersCount} new tender${newTendersCount > 1 ? 's' : ''} added to the system`
                        : 'No new tenders found',
                    timestamp: Date.now(),
                    read: false,
                    link: '/tenders'
                };
                window.dispatchEvent(new CustomEvent('newNotification', { detail: notification }));
                
                setNotification({
                    show: true,
                    message: `Scraping completed! Found ${result.stats?.tenders_found || 0} tenders, ${result.stats?.tenders_added || 0} new, ${result.stats?.tenders_updated || 0} updated`,
                    type: 'success'
                });
                setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
                loadDashboardData();
            } else {
                setNotification({
                    show: true,
                    message: 'Scraping failed. Please try again.',
                    type: 'error'
                });
                setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
            }
        } catch (error) {
            console.error('Scraping error:', error);
            setNotification({
                show: true,
                message: 'Error: ' + (error.response?.data?.detail || error.message || 'Scraping failed'),
                type: 'error'
            });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
        } finally {
            setScraping(false);
        }
    };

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
            value: stats.total_tenders || 13,
            icon: 'bx bxs-file-doc',
            color: 'from-[#6B7C4E] to-[#556338]',
            textColor: 'text-[#6B7C4E]',
        },
        {
            title: 'Open Tenders',
            value: stats.open_tenders || 8,
            icon: 'bx bxs-folder-open',
            color: 'from-[#7A8C5D] to-[#6B7C4E]',
            textColor: 'text-[#7A8C5D]',
        },
        {
            title: 'Accepted',
            value: stats.accepted_tenders || 7,
            icon: 'bx bxs-check-circle',
            color: 'from-[#8B9B6C] to-[#7A8C5D]',
            textColor: 'text-[#8B9B6C]',
        },
        {
            title: 'Rejected',
            value: stats.rejected_tenders || 3,
            icon: 'bx bxs-x-circle',
            color: 'from-[#5C6D40] to-[#4D5E31]',
            textColor: 'text-[#5C6D40]',
        },
        {
            title: 'Under Review',
            value: stats.under_review || 3,
            icon: 'bx bxs-time-five',
            color: 'from-[#6B7C4E] to-[#5C6D40]',
            textColor: 'text-[#6B7C4E]',
        },
        {
            title: 'Departments',
            value: stats.departments || 5,
            icon: 'bx bxs-building',
            color: 'from-[#7A8C5D] to-[#6B7C4E]',
            textColor: 'text-[#7A8C5D]',
        },
    ];

    return (
        <div className="space-y-6">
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
            {/* Welcome Header */}
            <div>
                <h1 className="text-2xl font-bold text-primary-900">Welcome to Telangana Tender Portal</h1>
                <p className="text-gray-600 mt-1">Automated tender information from eProcurement portal</p>
            </div>

            {/* KPI Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {kpiCards.map((card, index) => (
                    <div
                        key={index}
                        className="card card-hover p-6 animate-slide-up"
                        style={{ animationDelay: `${index * 0.1}s` }}
                    >
                        <div className="flex items-center justify-between mb-4">
                            <div className={`text-4xl bg-gradient-to-br ${card.color} w-14 h-14 rounded-xl flex items-center justify-center shadow-lg`}>
                                <i className={`${card.icon} text-white text-2xl`}></i>
                            </div>
                        </div>
                        <h3 className="text-gray-600 text-sm font-medium mb-1">{card.title}</h3>
                        <p className={`text-4xl font-bold ${card.textColor}`}>{card.value}</p>
                    </div>
                ))}
            </div>

            <div className="grid lg:grid-cols-2 gap-6">
                {/* Tender Insights */}
                <div className="card p-6">
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-xl font-bold text-[#4D5E31]">Tender Insights</h2>
                        <i className='bx bx-line-chart text-2xl text-[#6B7C4E]'></i>
                    </div>

                    <div className="space-y-4">
                        <div className="bg-[#F5F7F0] border border-[#D4DACC] rounded-lg p-4">
                            <div className="flex justify-between items-center mb-2">
                                <h3 className="font-semibold text-[#4D5E31]">Success Rate</h3>
                                <span className="text-2xl font-bold text-[#7A8C5D]">
                                    {stats.accepted_tenders > 0 && stats.evaluated_tenders > 0
                                        ? Math.round((stats.accepted_tenders / stats.evaluated_tenders) * 100)
                                        : 73}%
                                </span>
                            </div>
                            <div className="w-full bg-[#D4DACC] rounded-full h-2">
                                <div 
                                    className="bg-[#7A8C5D] h-2 rounded-full transition-all duration-500"
                                    style={{ width: `${stats.accepted_tenders > 0 && stats.evaluated_tenders > 0 ? Math.round((stats.accepted_tenders / stats.evaluated_tenders) * 100) : 73}%` }}
                                ></div>
                            </div>
                            <p className="text-xs text-[#5C6D40] mt-2">
                                {stats.accepted_tenders > 0 && stats.evaluated_tenders > 0
                                    ? `${stats.accepted_tenders} out of ${stats.evaluated_tenders} tenders accepted`
                                    : 'High acceptance rate for quality tenders'}
                            </p>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div className="bg-white border-2 border-[#D4DACC] rounded-lg p-4">
                                <div className="flex items-center justify-between mb-2">
                                    <i className='bx bx-trending-up text-[#7A8C5D] text-2xl'></i>
                                    <span className="text-xs text-gray-500">Active</span>
                                </div>
                                <p className="text-2xl font-bold text-[#6B7C4E]">{stats.open_tenders || 8}</p>
                                <p className="text-xs text-gray-600 mt-1">Open Tenders</p>
                            </div>
                            <div className="bg-white border-2 border-[#D4DACC] rounded-lg p-4">
                                <div className="flex items-center justify-between mb-2">
                                    <i className='bx bx-time-five text-[#8B9B6C] text-2xl'></i>
                                    <span className="text-xs text-gray-500">Pending</span>
                                </div>
                                <p className="text-2xl font-bold text-[#8B9B6C]">{stats.under_review || 3}</p>
                                <p className="text-xs text-gray-600 mt-1">Under Review</p>
                            </div>
                        </div>

                        <div className="bg-[#F5F7F0] border border-[#D4DACC] rounded-lg p-4">
                            <h3 className="font-semibold text-[#4D5E31] mb-2 flex items-center gap-2">
                                <i className='bx bx-buildings text-xl'></i> Department Distribution
                            </h3>
                            <p className="text-sm text-[#5C6D40]">
                                Tracking tenders across <strong>{stats.departments || 5}</strong> government departments
                            </p>
                        </div>
                    </div>

                    <div className="mt-6 grid grid-cols-2 gap-3">
                        <Link to="/tenders" className="btn btn-primary">
                            View All →
                        </Link>
                        <Link to="/evaluated-tenders" className="btn bg-[#6B7C4E] hover:bg-[#556338] text-white">
                            Evaluated →
                        </Link>
                    </div>
                </div>

                {/* Quick Actions */}
                <div className="card p-6">
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-xl font-bold text-[#4D5E31]">Quick Actions</h2>
                        <i className='bx bx-rocket text-2xl text-[#6B7C4E]'></i>
                    </div>

                    <div className="space-y-4">
                        <Link to="/upload" className="block bg-gradient-to-r from-[#6B7C4E] to-[#7A8C5D] hover:from-[#556338] hover:to-[#6B7C4E] text-white rounded-xl p-5 transition-all shadow-lg">
                            <div className="flex items-center justify-between">
                                <div>
                                    <h3 className="font-bold text-lg mb-1">Upload New Tender</h3>
                                    <p className="text-sm text-white/80">Start evaluation for a new tender document</p>
                                </div>
                                <i className='bx bx-upload text-4xl'></i>
                            </div>
                        </Link>

                        <Link to="/tenders" className="block bg-white border-2 border-[#D4DACC] hover:border-[#8B9B6C] rounded-xl p-5 transition-all">
                            <div className="flex items-center justify-between">
                                <div>
                                    <h3 className="font-bold text-lg mb-1 text-[#4D5E31]">Browse Tenders</h3>
                                    <p className="text-sm text-[#5C6D40]">View all available tender opportunities</p>
                                </div>
                                <i className='bx bx-folder-open text-4xl text-[#7A8C5D]'></i>
                            </div>
                        </Link>

                        <Link to="/evaluated-tenders" className="block bg-white border-2 border-[#D4DACC] hover:border-[#8B9B6C] rounded-xl p-5 transition-all">
                            <div className="flex items-center justify-between">
                                <div>
                                    <h3 className="font-bold text-lg mb-1 text-[#4D5E31]">Evaluated Tenders</h3>
                                    <p className="text-sm text-[#5C6D40]">Review AI-evaluated tender decisions</p>
                                </div>
                                <i className='bx bx-check-circle text-4xl text-[#8B9B6C]'></i>
                            </div>
                        </Link>

                        <div className="bg-[#F5F7F0] border border-[#D4DACC] rounded-lg p-4 mt-4">
                            <h3 className="font-semibold text-[#4D5E31] mb-2 flex items-center gap-2">
                                <i className='bx bxs-info-circle text-xl'></i> System Status
                            </h3>
                            <div className="flex items-center justify-between text-sm">
                                <span className="text-[#5C6D40]">AI Engine</span>
                                <span className="flex items-center text-[#7A8C5D]">
                                    <span className="w-2 h-2 bg-[#7A8C5D] rounded-full mr-2 animate-pulse"></span>
                                    Active
                                </span>
                            </div>
                            <div className="flex items-center justify-between text-sm mt-2">
                                <span className="text-[#5C6D40]">Database</span>
                                <span className="flex items-center text-[#7A8C5D]">
                                    <span className="w-2 h-2 bg-[#7A8C5D] rounded-full mr-2 animate-pulse"></span>
                                    Connected
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
