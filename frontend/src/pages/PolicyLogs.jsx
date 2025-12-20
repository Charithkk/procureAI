import { useState, useEffect } from 'react';

export default function PolicyLogs() {
    const [activeTab, setActiveTab] = useState('rules'); // rules, logs
    const [rules, setRules] = useState([]);
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = () => {
        // Mock policy rules
        setRules([
            {
                id: 'R1',
                name: 'Minimum Turnover Requirement',
                description: 'Bidder must have average annual turnover ≥ tender value × multiplier',
                parameters: { min_turnover_multiplier: 1.5 },
                category: 'Financial'
            },
            {
                id: 'R2',
                name: 'GST Registration',
                description: 'Bidder must have active GST registration',
                parameters: {},
                category: 'Legal'
            },
            {
                id: 'R3',
                name: 'Similar Work Experience',
                description: 'Bidder must have completed similar projects',
                parameters: { min_similar_projects: 2 },
                category: 'Technical'
            },
            {
                id: 'R4',
                name: 'Blacklist Check',
                description: 'Bidder must not be in blacklist registry',
                parameters: {},
                category: 'Risk'
            },
        ]);

        // Mock audit logs
        setLogs([
            {
                id: 1,
                timestamp: '2025-12-20 14:30:15',
                user: 'Officer Kumar',
                action: 'Evaluated Tender',
                tender: 'Road Construction T-001',
                bidder: 'ABC Builders',
                details: 'Ran complete evaluation workflow'
            },
            {
                id: 2,
                timestamp: '2025-12-20 13:15:42',
                user: 'System',
                action: 'Risk Assessment',
                tender: 'Road Construction T-001',
                bidder: 'XYZ Contractors',
                details: 'Marked as HIGH risk due to price collusion'
            },
            {
                id: 3,
                timestamp: '2025-12-20 12:05:33',
                user: 'Officer Sharma',
                action: 'Document Upload',
                tender: 'Bridge Project T-002',
                bidder: 'N/A',
                details: 'Uploaded tender pack (10 files)'
            },
        ]);

        setLoading(false);
    };

    if (loading) {
        return (
            <div className="flex justify-center items-center h-64">
                <div className="loading-spinner"></div>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* Page Header */}
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Policy & Audit Logs</h1>
                <p className="text-gray-600 mt-1">View evaluation rules and system audit trail</p>
            </div>

            {/* Tabs */}
            <div className="card">
                <div className="border-b border-gray-200">
                    <div className="flex space-x-1 p-1">
                        <button
                            onClick={() => setActiveTab('rules')}
                            className={`flex-1 py-3 px-4 text-center font-medium rounded-t-lg transition-all ${activeTab === 'rules'
                                    ? 'bg-white text-primary-700 border-b-2 border-primary-600'
                                    : 'text-gray-600 hover:bg-gray-50'
                                }`}
                        >
                            📐 Active Rules
                        </button>
                        <button
                            onClick={() => setActiveTab('logs')}
                            className={`flex-1 py-3 px-4 text-center font-medium rounded-t-lg transition-all ${activeTab === 'logs'
                                    ? 'bg-white text-primary-700 border-b-2 border-primary-600'
                                    : 'text-gray-600 hover:bg-gray-50'
                                }`}
                        >
                            📋 Audit Log
                        </button>
                    </div>
                </div>

                <div className="p-6">
                    {activeTab === 'rules' ? (
                        <RulesView rules={rules} />
                    ) : (
                        <LogsView logs={logs} />
                    )}
                </div>
            </div>
        </div>
    );
}

function RulesView({ rules }) {
    const categories = ['All', 'Legal', 'Financial', 'Technical', 'Risk'];
    const [selectedCategory, setSelectedCategory] = useState('All');

    const filteredRules = selectedCategory === 'All'
        ? rules
        : rules.filter(r => r.category === selectedCategory);

    return (
        <div className="space-y-4">
            {/* Category Filter */}
            <div className="flex items-center space-x-2">
                <span className="text-sm font-medium text-gray-700">Category:</span>
                {categories.map((cat) => (
                    <button
                        key={cat}
                        onClick={() => setSelectedCategory(cat)}
                        className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${selectedCategory === cat
                                ? 'bg-primary-100 text-primary-700'
                                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                            }`}
                    >
                        {cat}
                    </button>
                ))}
            </div>

            {/* Rules List */}
            <div className="space-y-3">
                {filteredRules.map((rule) => (
                    <div key={rule.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                        <div className="flex items-start justify-between">
                            <div className="flex-1">
                                <div className="flex items-center space-x-3 mb-2">
                                    <span className="badge badge-info text-xs">{rule.id}</span>
                                    <span className="badge bg-purple-100 text-purple-800 text-xs">{rule.category}</span>
                                    <h3 className="font-semibold text-gray-900">{rule.name}</h3>
                                </div>
                                <p className="text-sm text-gray-600 mb-3">{rule.description}</p>

                                {Object.keys(rule.parameters).length > 0 && (
                                    <div className="bg-gray-50 p-3 rounded-lg">
                                        <p className="text-xs font-semibold text-gray-700 mb-2">Parameters:</p>
                                        <div className="space-y-1">
                                            {Object.entries(rule.parameters).map(([key, value]) => (
                                                <div key={key} className="flex items-center space-x-2 text-xs">
                                                    <code className="bg-white px-2 py-1 rounded border border-gray-200 font-mono">
                                                        {key}: {JSON.stringify(value)}
                                                    </code>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}

function LogsView({ logs }) {
    return (
        <div className="space-y-4">
            {/* Filters */}
            <div className="flex items-center space-x-4">
                <input
                    type="text"
                    placeholder="Search logs..."
                    className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                />
                <button className="btn btn-secondary">
                    🔍 Filter
                </button>
            </div>

            {/* Logs Table */}
            <div className="overflow-x-auto">
                <table className="w-full">
                    <thead>
                        <tr className="border-b-2 border-gray-200">
                            <th className="text-left py-3 px-4 font-semibold text-gray-700">Timestamp</th>
                            <th className="text-left py-3 px-4 font-semibold text-gray-700">User</th>
                            <th className="text-left py-3 px-4 font-semibold text-gray-700">Action</th>
                            <th className="text-left py-3 px-4 font-semibold text-gray-700">Tender</th>
                            <th className="text-left py-3 px-4 font-semibold text-gray-700">Bidder</th>
                            <th className="text-left py-3 px-4 font-semibold text-gray-700">Details</th>
                        </tr>
                    </thead>
                    <tbody>
                        {logs.map((log) => (
                            <tr key={log.id} className="border-b border-gray-100 hover:bg-gray-50">
                                <td className="py-3 px-4 text-sm font-mono text-gray-600">{log.timestamp}</td>
                                <td className="py-3 px-4 font-medium text-gray-900">{log.user}</td>
                                <td className="py-3 px-4">
                                    <ActionBadge action={log.action} />
                                </td>
                                <td className="py-3 px-4 text-sm text-gray-700">{log.tender}</td>
                                <td className="py-3 px-4 text-sm text-gray-700">{log.bidder}</td>
                                <td className="py-3 px-4 text-sm text-gray-600">{log.details}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

function ActionBadge({ action }) {
    const config = {
        'Evaluated Tender': 'badge-success',
        'Risk Assessment': 'badge-warning',
        'Document Upload': 'badge-info',
    };

    return (
        <span className={`badge text-xs ${config[action] || 'badge-info'}`}>
            {action}
        </span>
    );
}
