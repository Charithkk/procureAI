import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { tenderAPI } from '../services/api';

export default function TendersList() {
    const [searchTerm, setSearchTerm] = useState('');
    const [selectedDepartment, setSelectedDepartment] = useState('all');
    const [selectedStatus, setSelectedStatus] = useState('all');
    const [allTenders, setAllTenders] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchTenders();
    }, []);

    const fetchTenders = async () => {
        try {
            setLoading(true);
            const response = await tenderAPI.getTenders();

            // Get tenders with compliance data
            const tendersWithCompliance = await Promise.all(
                response.data.map(async (tender) => {
                    try {
                        const complianceRes = await tenderAPI.getCompliance(tender.id);
                        return {
                            ...tender,
                            status: complianceRes.data.status,
                            risk_score: complianceRes.data.risk_score,
                            reasoning: complianceRes.data.reasoning
                        };
                    } catch (err) {
                        console.log('Compliance not found for tender:', tender.id);
                        return null;
                    }
                })
            );

            // Filter out null values (tenders without compliance)
            const validTenders = tendersWithCompliance.filter(t => t && t.status);
            console.log('Loaded tenders:', validTenders);
            setAllTenders(validTenders);
        } catch (error) {
            console.error('Failed to fetch tenders:', error);
            setAllTenders([]);
        } finally {
            setLoading(false);
        }
    };

    // Telangana main departments
    const departments = [
        'All Departments',
        'R&B - TELANGANA',
        'PRED - TELANGANA',
        'GHMC',
        'Irrigation',
        'Health'
    ];

    // Filter tenders
    const filteredTenders = allTenders.filter(tender => {
        const matchesSearch = tender.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
            tender.tender_id.includes(searchTerm);
        const matchesDepartment = selectedDepartment === 'all' ||
            selectedDepartment === 'All Departments' ||
            tender.department.includes(selectedDepartment);
        const matchesStatus = selectedStatus === 'all' || tender.status === selectedStatus;

        return matchesSearch && matchesDepartment && matchesStatus;
    });

    const getStatusBadge = (status) => {
        const styles = {
            'ACCEPT': 'bg-green-100 text-green-800 border-green-200',
            'REJECT': 'bg-red-100 text-red-800 border-red-200',
            'NEEDS_REVIEW': 'bg-yellow-100 text-yellow-800 border-yellow-200',
        };
        return styles[status] || 'bg-gray-100 text-gray-800';
    };

    const formatDate = (dateString) => {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleDateString('en-IN', {
            day: '2-digit',
            month: 'short',
            year: 'numeric'
        });
    };

    const stats = {
        total: allTenders.length,
        accepted: allTenders.filter(t => t.status === 'ACCEPT').length,
        rejected: allTenders.filter(t => t.status === 'REJECT').length,
        review: allTenders.filter(t => t.status === 'NEEDS_REVIEW').length,
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-2xl font-bold text-primary-900">Evaluated Tenders</h1>
                <p className="text-gray-600 mt-1">View all tenders with AI evaluation results</p>
            </div>

            {loading ? (
                <div className="flex items-center justify-center h-64">
                    <div className="text-center">
                        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
                        <p className="mt-4 text-gray-600">Loading tenders...</p>
                    </div>
                </div>
            ) : (
                <>
                    {/* Stats Summary */}
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        <div className="card p-4">
                            <div className="text-sm text-gray-600">Total Evaluated</div>
                            <div className="text-2xl font-bold text-primary-600">{stats.total}</div>
                        </div>
                        <div className="card p-4">
                            <div className="text-sm text-gray-600">Accepted</div>
                            <div className="text-2xl font-bold text-green-600">{stats.accepted}</div>
                        </div>
                        <div className="card p-4">
                            <div className="text-sm text-gray-600">Rejected</div>
                            <div className="text-2xl font-bold text-red-600">{stats.rejected}</div>
                        </div>
                        <div className="card p-4">
                            <div className="text-sm text-gray-600">Under Review</div>
                            <div className="text-2xl font-bold text-yellow-600">{stats.review}</div>
                        </div>
                    </div>

                    {/* Filters */}
                    <div className="card p-6">
                        <div className="grid md:grid-cols-3 gap-4">
                            {/* Search */}
                            <div className="md:col-span-1">
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Search Tenders
                                </label>
                                <div className="relative">
                                    <i className='bx bx-search absolute left-3 top-1/2 -translate-y-1/2 text-gray-400'></i>
                                    <input
                                        type="text"
                                        placeholder="Search by title or ID..."
                                        value={searchTerm}
                                        onChange={(e) => setSearchTerm(e.target.value)}
                                        className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                                    />
                                </div>
                            </div>

                            {/* Department Filter */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Department
                                </label>
                                <select
                                    value={selectedDepartment}
                                    onChange={(e) => setSelectedDepartment(e.target.value)}
                                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                                >
                                    <option value="all">All Departments</option>
                                    {departments.slice(1).map((dept) => (
                                        <option key={dept} value={dept}>{dept}</option>
                                    ))}
                                </select>
                            </div>

                            {/* Status Filter */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Evaluation Status
                                </label>
                                <select
                                    value={selectedStatus}
                                    onChange={(e) => setSelectedStatus(e.target.value)}
                                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                                >
                                    <option value="all">All Status</option>
                                    <option value="ACCEPT">Accepted</option>
                                    <option value="REJECT">Rejected</option>
                                    <option value="NEEDS_REVIEW">Under Review</option>
                                </select>
                            </div>
                        </div>
                    </div>

                    {/* Results Count */}
                    <div className="flex justify-between items-center">
                        <p className="text-sm text-gray-600">
                            Showing <span className="font-semibold">{filteredTenders.length}</span> of{' '}
                            <span className="font-semibold">{allTenders.length}</span> tenders
                        </p>
                        {(searchTerm || selectedDepartment !== 'all' || selectedStatus !== 'all') && (
                            <button
                                onClick={() => {
                                    setSearchTerm('');
                                    setSelectedDepartment('all');
                                    setSelectedStatus('all');
                                }}
                                className="text-sm text-primary-600 hover:text-primary-700 font-medium"
                            >
                                Clear Filters
                            </button>
                        )}
                    </div>

                    {/* Tenders List */}
                    <div className="space-y-4">
                        {filteredTenders.length === 0 ? (
                            <div className="card p-12 text-center">
                                <i className='bx bx-search-alt text-6xl text-gray-300 mb-4'></i>
                                <p className="text-gray-500">No tenders found matching your filters</p>
                            </div>
                        ) : (
                            filteredTenders.map((tender) => (
                                <div key={tender.id} className="card p-6 hover:shadow-lg transition-shadow">
                                    <div className="flex items-start justify-between mb-3">
                                        <div className="flex-1">
                                            <div className="flex items-center gap-3 mb-2">
                                                <span className="badge badge-info font-mono text-xs">
                                                    {tender.tender_id}
                                                </span>
                                                <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getStatusBadge(tender.status)}`}>
                                                    {tender.status}
                                                </span>
                                            </div>
                                            <Link
                                                to={`/tenders/${tender.id}`}
                                                className="text-lg font-semibold text-primary-900 hover:text-primary-700"
                                            >
                                                {tender.title}
                                            </Link>
                                        </div>
                                        <div className="text-right ml-4">
                                            <div className="text-xs text-gray-500 mb-1">Risk Score</div>
                                            <div className={`text-xl font-bold ${tender.risk_score > 70 ? 'text-red-600' :
                                                    tender.risk_score > 40 ? 'text-yellow-600' :
                                                        'text-green-600'
                                                }`}>
                                                {tender.risk_score}/100
                                            </div>
                                        </div>
                                    </div>

                                    <p className="text-sm text-gray-700 mb-3">
                                        <i className='bx bx-building mr-1'></i>
                                        {tender.department}
                                    </p>

                                    <div className="bg-gray-50 rounded-lg p-3 mb-3">
                                        <p className="text-sm text-gray-800">{tender.reasoning}</p>
                                    </div>

                                    <div className="flex items-center justify-between text-sm">
                                        <span className="text-gray-600">
                                            <i className='bx bx-calendar mr-1'></i>
                                            Closes: {formatDate(tender.close_date)}
                                        </span>
                                        <div className="flex items-center space-x-3">
                                            {tender.status === 'ACCEPT' && (
                                                <Link
                                                    to={`/bids/${tender.id}`}
                                                    className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium text-xs flex items-center space-x-1"
                                                >
                                                    <i className='bx bx-receipt'></i>
                                                    <span>View Bids</span>
                                                </Link>
                                            )}
                                            <Link
                                                to={`/tenders/${tender.id}`}
                                                className="text-primary-600 hover:text-primary-700 font-medium"
                                            >
                                                View Details →
                                            </Link>
                                        </div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </>
            )}
        </div>
    );
}
