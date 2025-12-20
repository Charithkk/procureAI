import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

export default function BlacklistRisk() {
    const [filter, setFilter] = useState('all'); // all, high-risk, candidates, blacklisted
    const [riskBidders, setRiskBidders] = useState([]);
    const [blacklisted, setBlacklisted] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {


        // Mock data for demonstration
        setRiskBidders([
            {
                id: '1',
                name: 'Dodgy Builders',
                tenders: ['T-001', 'T-003'],
                riskLevel: 'HIGH',
                reason: 'Previously blacklisted, inactive GST',
                blacklistStatus: 'blacklisted'
            },
        ]);

        setBlacklisted([
            {
                id: '1',
                name: 'Dodgy Builders',
                gst: '07AACCP9481D1Z9',
                dateAdded: '2023-06-15',
                reason: 'Previous tender fraud - submitted fake documents',
                addedBy: 'Officer Kumar'
            },
        ]);

        setLoading(false);
    };

    const filteredBidders = riskBidders.filter(bidder => {
        if (filter === 'all') return true;
        if (filter === 'high-risk') return bidder.riskLevel === 'HIGH';
        if (filter === 'candidates') return bidder.blacklistStatus === 'candidate';
        if (filter === 'blacklisted') return bidder.blacklistStatus === 'blacklisted';
        return true;
    });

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
                <h1 className="text-2xl font-bold text-gray-900">Blacklist & Risk Management</h1>
                <p className="text-gray-600 mt-1">Monitor high-risk bidders and manage blacklist registry</p>
            </div>

            {/* Filters */}
            <div className="card p-4">
                <div className="flex items-center space-x-2">
                    <span className="text-sm font-medium text-gray-700">Show:</span>
                    <FilterButton active={filter === 'all'} onClick={() => setFilter('all')} label="All" />
                    <FilterButton active={filter === 'high-risk'} onClick={() => setFilter('high-risk')} label="High Risk Only" />
                    <FilterButton active={filter === 'candidates'} onClick={() => setFilter('candidates')} label="Blacklist Candidates" />
                    <FilterButton active={filter === 'blacklisted'} onClick={() => setFilter('blacklisted')} label="Already Blacklisted" />
                </div>
            </div>

            {/* Risk Table */}
            <div className="card p-6">
                <h2 className="text-xl font-bold mb-4">Risk Assessment</h2>

                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead>
                            <tr className="border-b-2 border-gray-200">
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Bidder Name</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Tender ID(s)</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Risk Level</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Key Risk Reason</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Blacklist Status</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filteredBidders.length === 0 ? (
                                <tr>
                                    <td colSpan="6" className="text-center py-12 text-gray-500">
                                        <div className="text-6xl mb-4">🎉</div>
                                        <p className="text-lg font-semibold">No risk items found</p>
                                        <p className="text-sm mt-2">Run tender evaluations to see risk assessments</p>
                                    </td>
                                </tr>
                            ) : (
                                filteredBidders.map((bidder) => (
                                    <tr key={bidder.id} className="border-b border-gray-100 hover:bg-gray-50">
                                        <td className="py-4 px-4">
                                            <p className="font-semibold text-gray-900">{bidder.name}</p>
                                        </td>
                                        <td className="py-4 px-4">
                                            <div className="flex flex-wrap gap-2">
                                                {bidder.tenders.map((tid) => (
                                                    <span key={tid} className="badge badge-info text-xs">{tid}</span>
                                                ))}
                                            </div>
                                        </td>
                                        <td className="py-4 px-4">
                                            <RiskBadge level={bidder.riskLevel} />
                                        </td>
                                        <td className="py-4 px-4">
                                            <p className="text-sm text-gray-700 line-clamp-2">{bidder.reason}</p>
                                        </td>
                                        <td className="py-4 px-4">
                                            <BlacklistBadge status={bidder.blacklistStatus} />
                                        </td>
                                        <td className="py-4 px-4">
                                            <div className="flex space-x-2">
                                                <button className="text-primary-600 hover:text-primary-700 text-sm font-medium">
                                                    View Details
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Blacklist Registry */}
            <div className="card p-6">
                <div className="flex justify-between items-center mb-4">
                    <h2 className="text-xl font-bold">Blacklist Registry</h2>
                    <button className="btn btn-secondary text-sm">
                        📥 Export CSV
                    </button>
                </div>

                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead>
                            <tr className="border-b-2 border-gray-200">
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Name</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">GST/CIN</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Date Added</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Reason</th>
                                <th className="text-left py-3 px-4 font-semibold text-gray-700">Added By</th>
                            </tr>
                        </thead>
                        <tbody>
                            {blacklisted.length === 0 ? (
                                <tr>
                                    <td colSpan="5" className="text-center py-8 text-gray-500">
                                        No blacklisted vendors
                                    </td>
                                </tr>
                            ) : (
                                blacklisted.map((vendor) => (
                                    <tr key={vendor.id} className="border-b border-gray-100">
                                        <td className="py-4 px-4 font-semibold text-gray-900">{vendor.name}</td>
                                        <td className="py-4 px-4 font-mono text-sm text-gray-600">{vendor.gst}</td>
                                        <td className="py-4 px-4 text-gray-600">{vendor.dateAdded}</td>
                                        <td className="py-4 px-4 text-sm text-gray-700">{vendor.reason}</td>
                                        <td className="py-4 px-4 text-gray-600">{vendor.addedBy}</td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}

function FilterButton({ active, onClick, label }) {
    return (
        <button
            onClick={onClick}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${active
                    ? 'bg-primary-100 text-primary-700 ring-2 ring-primary-500'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
        >
            {label}
        </button>
    );
}

function RiskBadge({ level }) {
    const config = {
        LOW: 'risk-low',
        MEDIUM: 'risk-medium',
        HIGH: 'risk-high',
    };

    return (
        <span className={`badge px-4 py-1 ${config[level] || config.LOW}`}>
            {level} RISK
        </span>
    );
}

function BlacklistBadge({ status }) {
    if (status === 'blacklisted') {
        return <span className="badge badge-danger">Blacklisted</span>;
    }
    if (status === 'candidate') {
        return <span className="badge badge-warning">Candidate</span>;
    }
    return <span className="badge badge-info">None</span>;
}
