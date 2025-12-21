import { Link, useLocation } from 'react-router-dom';
import { useState, useEffect, useRef } from 'react';
import ChatbotWidget from './ChatbotWidget';
import 'boxicons/css/boxicons.min.css';

export default function Layout({ children }) {
    const location = useLocation();
    const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
    const [showNotifications, setShowNotifications] = useState(false);
    const [notifications, setNotifications] = useState([]);
    const [unreadCount, setUnreadCount] = useState(0);
    const notificationRef = useRef(null);

    // Load notifications from localStorage on mount
    useEffect(() => {
        const stored = localStorage.getItem('procureai_notifications');
        if (stored) {
            const parsed = JSON.parse(stored);
            setNotifications(parsed);
            setUnreadCount(parsed.filter(n => !n.read).length);
        }

        // Listen for new notification events
        const handleNewNotification = (e) => {
            const newNotif = e.detail;
            setNotifications(prev => {
                const updated = [newNotif, ...prev].slice(0, 50); // Keep last 50
                localStorage.setItem('procureai_notifications', JSON.stringify(updated));
                return updated;
            });
            setUnreadCount(prev => prev + 1);
        };

        window.addEventListener('newNotification', handleNewNotification);
        return () => window.removeEventListener('newNotification', handleNewNotification);
    }, []);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (notificationRef.current && !notificationRef.current.contains(event.target)) {
                setShowNotifications(false);
            }
        };

        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const markAsRead = (id) => {
        setNotifications(prev => {
            const updated = prev.map(n => n.id === id ? { ...n, read: true } : n);
            localStorage.setItem('procureai_notifications', JSON.stringify(updated));
            return updated;
        });
        setUnreadCount(prev => Math.max(0, prev - 1));
    };

    const markAllAsRead = () => {
        setNotifications(prev => {
            const updated = prev.map(n => ({ ...n, read: true }));
            localStorage.setItem('procureai_notifications', JSON.stringify(updated));
            return updated;
        });
        setUnreadCount(0);
    };

    const clearAll = () => {
        setNotifications([]);
        setUnreadCount(0);
        localStorage.setItem('procureai_notifications', JSON.stringify([]));
    };

    const getNotificationIcon = (type) => {
        switch(type) {
            case 'ACCEPT': return { icon: 'bx-check-circle', color: 'text-green-600' };
            case 'REJECT': return { icon: 'bx-x-circle', color: 'text-red-600' };
            case 'NEEDS_REVIEW': return { icon: 'bx-error-circle', color: 'text-yellow-600' };
            case 'scrape': return { icon: 'bx-refresh', color: 'text-blue-600' };
            case 'bid': return { icon: 'bx-file', color: 'text-purple-600' };
            default: return { icon: 'bx-bell', color: 'text-gray-600' };
        }
    };

    const getTimeAgo = (timestamp) => {
        const seconds = Math.floor((Date.now() - timestamp) / 1000);
        if (seconds < 60) return 'Just now';
        const minutes = Math.floor(seconds / 60);
        if (minutes < 60) return `${minutes}m ago`;
        const hours = Math.floor(minutes / 60);
        if (hours < 24) return `${hours}h ago`;
        const days = Math.floor(hours / 24);
        return `${days}d ago`;
    };

    const isActive = (path) => {
        return location.pathname === path || location.pathname.startsWith(path + '/');
    };

    const navItems = [
        { path: '/', label: 'Overview', icon: 'bx bxs-dashboard' },
        { path: '/tenders', label: 'All Tenders', icon: 'bx bxs-data' },
        { path: '/evaluated-tenders', label: 'Evaluated', icon: 'bx bxs-check-circle' },
    ];

    return (
        <div className="min-h-screen bg-gray-50 flex font-sans">
            {/* Left Sidebar */}
            <aside className={`${sidebarCollapsed ? 'w-20' : 'w-64'} bg-primary-900 border-r border-primary-800 fixed h-full overflow-y-auto transition-all duration-300 z-50 flex flex-col shadow-xl`}>
                {/* Logo Section & Collapse Toggle */}
                <div className={`p-4 border-b border-primary-800 bg-primary-950 flex items-center ${sidebarCollapsed ? 'justify-center flex-col gap-4' : 'justify-between'}`}>
                    <Link to="/" className={`flex items-center ${sidebarCollapsed ? 'justify-center' : 'space-x-3'} group`}>
                        <div className="w-8 h-8 bg-primary-700 rounded-lg flex items-center justify-center shadow-lg group-hover:bg-primary-600 transition-colors flex-shrink-0 border border-primary-600">
                            <i className='bx bxs-layer text-lg text-white'></i>
                        </div>
                        {!sidebarCollapsed && (
                            <div>
                                <h1 className="text-lg font-bold text-white tracking-tight leading-4">ProcureAI</h1>
                                <p className="text-[9px] uppercase text-primary-300 tracking-wider font-semibold">Enterprise</p>
                            </div>
                        )}
                    </Link>

                    {/* Toggle Button (Top) */}
                    <button
                        onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
                        className={`text-primary-400 hover:text-white transition-colors p-1 rounded hover:bg-primary-800 ${sidebarCollapsed ? '' : ''}`}
                        title={sidebarCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
                    >
                        <i className={`bx ${sidebarCollapsed ? 'bx-chevrons-right' : 'bx-chevrons-left'} text-xl`}></i>
                    </button>
                </div>

                {/* Navigation */}
                <nav className="p-4 space-y-1 flex-1">
                    {navItems.map((item) => (
                        <Link
                            key={item.path}
                            to={item.path}
                            className={`flex items-center ${sidebarCollapsed ? 'justify-center' : 'space-x-3'} px-4 py-3 rounded-lg font-medium transition-all duration-200 ${isActive(item.path)
                                ? 'bg-primary-800 text-white shadow-md border-l-4 border-white'
                                : 'text-primary-300 hover:bg-primary-800 hover:text-white border-l-4 border-transparent'
                                }`}
                            title={sidebarCollapsed ? item.label : ''}
                        >
                            <span className={`text-xl flex-shrink-0 ${item.icon}`}></span>
                            {!sidebarCollapsed && <span className="tracking-wide text-sm">{item.label}</span>}
                        </Link>
                    ))}
                </nav>
            </aside>

            {/* Main Content Area */}
            <div className={`flex-1 ${sidebarCollapsed ? 'ml-20' : 'ml-64'} transition-all duration-300`}>
                {/* Top Bar */}
                <header className="bg-white border-b border-gray-200 sticky top-0 z-40 shadow-sm">
                    <div className="px-6 py-4 flex justify-between items-center">
                        <div className="flex items-center space-x-4">
                            <h2 className="text-lg font-semibold text-primary-900">
                                {navItems.find(item => isActive(item.path))?.label || 'Telangana Tenders'}
                            </h2>
                        </div>

                        <div className="flex items-center space-x-4">
                            {/* Notification Bell */}
                            <div className="relative" ref={notificationRef}>
                                <button
                                    onClick={() => setShowNotifications(!showNotifications)}
                                    className="relative p-2 text-gray-600 hover:text-primary-700 hover:bg-gray-100 rounded-lg transition-colors"
                                >
                                    <i className='bx bx-bell text-2xl'></i>
                                    {unreadCount > 0 && (
                                        <span className="absolute top-0 right-0 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center font-bold">
                                            {unreadCount > 9 ? '9+' : unreadCount}
                                        </span>
                                    )}
                                </button>

                                {/* Notification Dropdown */}
                                {showNotifications && (
                                    <div className="absolute right-0 mt-2 w-96 bg-white rounded-lg shadow-2xl border border-gray-200 z-50">
                                        {/* Header */}
                                        <div className="p-4 border-b border-gray-200 flex items-center justify-between bg-gray-50">
                                            <h3 className="font-semibold text-gray-900">Notifications</h3>
                                            <div className="flex items-center gap-2">
                                                {unreadCount > 0 && (
                                                    <button
                                                        onClick={markAllAsRead}
                                                        className="text-xs text-primary-600 hover:text-primary-700 font-medium"
                                                    >
                                                        Mark all read
                                                    </button>
                                                )}
                                                <button
                                                    onClick={clearAll}
                                                    className="text-xs text-gray-500 hover:text-gray-700"
                                                >
                                                    Clear all
                                                </button>
                                            </div>
                                        </div>

                                        {/* Notification List */}
                                        <div className="max-h-96 overflow-y-auto">
                                            {notifications.length === 0 ? (
                                                <div className="p-8 text-center text-gray-500">
                                                    <i className='bx bx-bell-off text-4xl mb-2'></i>
                                                    <p className="text-sm">No notifications yet</p>
                                                </div>
                                            ) : (
                                                notifications.map((notif) => {
                                                    const iconData = getNotificationIcon(notif.type);
                                                    return (
                                                        <div
                                                            key={notif.id}
                                                            onClick={() => {
                                                                markAsRead(notif.id);
                                                                if (notif.link) window.location.href = notif.link;
                                                            }}
                                                            className={`p-4 border-b border-gray-100 hover:bg-gray-50 cursor-pointer transition-colors ${
                                                                !notif.read ? 'bg-blue-50' : ''
                                                            }`}
                                                        >
                                                            <div className="flex items-start gap-3">
                                                                <i className={`bx ${iconData.icon} text-2xl ${iconData.color} flex-shrink-0 mt-0.5`}></i>
                                                                <div className="flex-1 min-w-0">
                                                                    <p className="text-sm text-gray-900 font-medium mb-1">
                                                                        {notif.title}
                                                                    </p>
                                                                    <p className="text-xs text-gray-600 mb-1">
                                                                        {notif.message}
                                                                    </p>
                                                                    <p className="text-xs text-gray-400">
                                                                        {getTimeAgo(notif.timestamp)}
                                                                    </p>
                                                                </div>
                                                                {!notif.read && (
                                                                    <div className="w-2 h-2 bg-blue-600 rounded-full flex-shrink-0 mt-2"></div>
                                                                )}
                                                            </div>
                                                        </div>
                                                    );
                                                })
                                            )}
                                        </div>
                                    </div>
                                )}
                            </div>

                            {/* Official Portal Link */}
                            <a
                                href="https://tender.telangana.gov.in/"
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-sm text-primary-700 hover:text-primary-800 font-medium flex items-center space-x-1"
                            >
                                <span>Official Portal</span>
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                                </svg>
                            </a>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <main className="p-6">
                    <div className="animate-fade-in">
                        {children}
                    </div>
                </main>

                {/* Footer */}
                <footer className="bg-white border-t border-gray-200 py-4 px-6">
                    <p className="text-sm text-gray-600 text-center">
                        Data sourced from{' '}
                        <a href="https://tender.telangana.gov.in/" target="_blank" rel="noopener noreferrer" className="text-primary-600 hover:text-primary-700 underline">
                            Telangana eProcurement Portal
                        </a>
                        {' '}• For official information, please visit the source portal
                    </p>
                </footer>
            </div>

            {/* Chatbot Widget */}
            <ChatbotWidget />
        </div>
    );
}
