import { Link, useLocation } from 'react-router-dom';
import { useState } from 'react';
import ChatbotWidget from './ChatbotWidget';
import 'boxicons/css/boxicons.min.css';

export default function Layout({ children }) {
    const location = useLocation();
    const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

    const isActive = (path) => {
        return location.pathname === path || location.pathname.startsWith(path + '/');
    };

    const navItems = [
        { path: '/', label: 'Overview', icon: 'bx bxs-dashboard' },
        { path: '/tenders', label: 'Tenders', icon: 'bx bxs-data' },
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
