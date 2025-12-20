import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { tenderAPI } from '../services/api';

export default function TenderList() {
    const [tenders, setTenders] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('ALL'); // ALL, OPEN, CLOSED
    const [scraping, setScraping] = useState(false);
    const [scrapeResult, setScrapeResult] = useState(null);

    useEffect(() => {
        loadTenders();
    }, [filter]);

    const loadTenders = async () => {
        setLoading(true);
        try {
            const params = filter !== 'ALL' ? { status: filter } : {};
            const response = await tenderAPI.getTenders(params);
            setTenders(response.data);
        } catch (error) {
            console.error('Error loading tenders:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleManualScrape = async () => {
        setScraping(true);
        setScrapeResult(null);

        try {
            const response = await tenderAPI.triggerScrape();
            setScrapeResult({
                status: 'success',
                data: response.data
            });

            // Reload tenders after scraping
            setTimeout(() => {
                loadTenders();
            }, 2000);
        } catch (error) {
            setScrapeResult({
                status: 'error',
                message: error.response?.data?.detail || 'Scraping failed'
            });
        } finally {
            setScraping(false);
        }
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

    const getStatusBadge = (status) => {
        const badges = {
            OPEN: 'badge-success',
            CLOSED: 'badge-danger',
            CANCELLED: 'bg-gray-100 text-gray-800',
        };
        return badges[status] || 'badge-info';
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
            {/* Header */}
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
                        <i className='bx bxs-institution text-primary-700'></i> Telangana eProcurement Tenders
                    </h1>
                    <p className="text-gray-600 mt-1 pl-9">Public tender information from official portal</p>
                </div>
                <button
                    onClick={handleManualScrape}
                    disabled={scraping}
                    className="btn btn-primary"
                >
                    {scraping ? (
                        <>
                            <span className="loading-spinner mr-2"></span>
                            Scraping...
                        </>
                    ) : (
                        <><i className='bx bx-refresh mr-2' ></i> Refresh Tenders</>
                    )}
                </button>
            </div>

            {/* Scrape Result */}
            {scrapeResult && (
                <div className={`p-4 rounded-lg border flex items-start gap-3 ${scrapeResult.status === 'success'
                    ? 'bg-green-50 border-green-200 text-green-800'
                    : 'bg-red-50 border-red-200 text-red-800'
                    }`}>
                    <i className={`text-xl bx ${scrapeResult.status === 'success' ? 'bxs-check-circle' : 'bxs-error-circle'}`}></i>
                    {scrapeResult.status === 'success' ? (
                        <div>
                            <p className="font-semibold">Scraping completed successfully!</p>
                            <p className="text-sm mt-1">
                                Found: {scrapeResult.data.stats?.found || 0} |
                                Added: {scrapeResult.data.stats?.added || 0} |
                                Updated: {scrapeResult.data.stats?.updated || 0} |
                                Closed: {scrapeResult.data.stats?.closed || 0}
                            </p>
                        </div>
                    ) : (
                        <p className="font-semibold">{scrapeResult.message}</p>
                    )}
                </div>
            )}

            {/* Filters */}
            <div className="card p-4">
                <div className="flex items-center space-x-2">
                    <i className='bx bx-filter-alt text-gray-500 mr-1'></i>
                    <span className="text-sm font-medium text-gray-700">Filter:</span>
                    <FilterButton active={filter === 'ALL'} onClick={() => setFilter('ALL')} label="All Tenders" />
                    <FilterButton active={filter === 'OPEN'} onClick={() => setFilter('OPEN')} label="Open" />
                    <FilterButton active={filter === 'CLOSED'} onClick={() => setFilter('CLOSED')} label="Closed" />
                </div>
            </div>

            {/* Disclaimer */}
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 flex gap-3">
                <i className='bx bx-info-circle text-yellow-600 mt-0.5'></i>
                <p className="text-sm text-yellow-800">
                    <strong>Disclaimer:</strong> Tender information is sourced from the
                    <a href="https://tender.telangana.gov.in/" target="_blank" rel="noopener noreferrer" className="underline ml-1 font-semibold">
                        Telangana eProcurement portal
                    </a> and is for reference only. The official portal is the final authority.
                </p>
            </div>

            {/* Tender Table */}
            <div className="card overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead className="bg-primary-100 border-b-2 border-primary-300">
                            <tr>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Tender ID</th>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Title</th>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Department</th>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Published</th>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Closing Date</th>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Status</th>
                                <th className="text-left py-3 px-4 font-semibold text-primary-900">Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {tenders.length === 0 ? (
                                <tr>
                                    <td colSpan="7" className="text-center py-12 text-gray-500">
                                        <i className='bx bx-folder-open text-6xl mb-4 text-gray-300 block'></i>
                                        <p className="text-lg font-semibold">No tenders found</p>
                                        <p className="text-sm mt-2">Click "Refresh Tenders" to scrape the latest data</p>
                                    </td>
                                </tr>
                            ) : (
                                tenders.map((tender) => (
                                    <tr key={tender.id} className="border-b border-gray-100 hover:bg-primary-50 transition-colors">
                                        <td className="py-3 px-4">
                                            <span className="font-mono text-sm text-primary-700 font-semibold bg-primary-50 px-2 py-1 rounded border border-primary-200">
                                                {tender.tender_id}
                                            </span>
                                        </td>
                                        <td className="py-3 px-4">
                                            <p className="font-medium text-gray-900 line-clamp-2">{tender.title}</p>
                                        </td>
                                        <td className="py-3 px-4 text-sm text-gray-700">
                                            {tender.department || 'N/A'}
                                        </td>
                                        <td className="py-3 px-4 text-sm text-gray-600">
                                            {formatDate(tender.publish_date)}
                                        </td>
                                        <td className="py-3 px-4 text-sm text-gray-600">
                                            {formatDate(tender.close_date)}
                                        </td>
                                        <td className="py-3 px-4">
                                            <span className={`badge ${getStatusBadge(tender.status)}`}>
                                                {tender.status}
                                            </span>
                                        </td>
                                        <td className="py-3 px-4">
                                            <Link
                                                to={`/tenders/${tender.id}`}
                                                className="btn btn-sm btn-outline-primary inline-flex items-center"
                                            >
                                                Details <i className='bx bx-right-arrow-alt ml-1'></i>
                                            </Link>
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Total Count */}
            {tenders.length > 0 && (
                <p className="text-sm text-gray-600 text-center">
                    Showing {tenders.length} tender{tenders.length !== 1 ? 's' : ''}
                </p>
            )}
        </div>
    );
}

function FilterButton({ active, onClick, label }) {
    return (
        <button
            onClick={onClick}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${active
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
        >
            {label}
        </button>
    );
}
