import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { tenderAPI } from '../services/api';
import jsPDF from 'jspdf';

export default function TenderDetail() {
    const { tenderId } = useParams();
    const [tender, setTender] = useState(null);
    const [loading, setLoading] = useState(true);
    const [compliance, setCompliance] = useState(null);
    const [screening, setScreening] = useState(false);
    const [screeningStep, setScreeningStep] = useState(0);
    const [notification, setNotification] = useState({ show: false, message: '', type: '' });

    useEffect(() => {
        loadTenderDetail();
    }, [tenderId]);

    const loadTenderDetail = async () => {
        setLoading(true);
        try {
            const response = await tenderAPI.getTenderById(tenderId);
            setTender(response.data);
        } catch (error) {
            console.error('Error loading tender details:', error);
        } finally {
            setLoading(false);
        }
    };



    const handleScreening = async () => {
        setScreening(true);
        setScreeningStep(0);

        const steps = [
            "📥 Fetching Internal Policy Database...",
            "🔍 Analyzing Tender Requirements...",
            "⚖️ Checking Financial & Technical Eligibility...",
            "🤖 Generating AI Decision..."
        ];

        const interval = setInterval(() => {
            setScreeningStep(prev => (prev < steps.length - 1 ? prev + 1 : prev));
        }, 800);

        try {
            const response = await tenderAPI.evaluateTender(tender.id);
            clearInterval(interval);
            setScreeningStep(steps.length);
            setTimeout(() => {
                setCompliance(response.data);
                setScreening(false);
                
                // Trigger dashboard refresh
                localStorage.setItem('tender_evaluated', Date.now().toString());
                window.dispatchEvent(new Event('tenderEvaluated'));
                
                // Add notification
                const notification = {
                    id: Date.now().toString(),
                    type: response.data.status,
                    title: `Tender ${response.data.status === 'ACCEPT' ? 'Accepted' : response.data.status === 'REJECT' ? 'Rejected' : 'Needs Review'}`,
                    message: `${tender.title.substring(0, 60)}...`,
                    timestamp: Date.now(),
                    read: false,
                    link: `/tenders/${tender.id}`
                };
                window.dispatchEvent(new CustomEvent('newNotification', { detail: notification }));
                
                // Show notification if tender was rejected
                if (response.data.status === 'REJECT') {
                    setTimeout(() => {
                        setNotification({
                            show: true,
                            message: 'Email notification sent to pamedipagaraphel@gmail.com with rejection report',
                            type: 'success'
                        });
                        setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
                    }, 1000);
                }
            }, 500);
        } catch (error) {
            console.error('Screening failed:', error);
            clearInterval(interval);
            setScreening(false);
            
            // Show error result instead of alert
            setCompliance({
                status: 'NEEDS_REVIEW',
                reasoning: error.response?.data?.detail || 'Evaluation failed due to network or timeout error. Please try again.',
                risk_score: 50,
                matched_policies: '[]',
                created_at: new Date().toISOString()
            });
        }
    };

    const handleSendToGmail = () => {
        if (!compliance || !tender) return;

        // Parse policies
        let policiesList = [];
        try {
            policiesList = JSON.parse(compliance.matched_policies || '[]');
        } catch (e) {
            console.error('Error parsing policies:', e);
        }

        // Generate PDF
        const pdf = new jsPDF();
        const pageWidth = pdf.internal.pageSize.width;
        const margin = 20;
        const maxWidth = pageWidth - 2 * margin;
        let yPosition = 20;

        // Header
        pdf.setFillColor(220, 38, 38); // Red color
        pdf.rect(0, 0, pageWidth, 40, 'F');
        pdf.setTextColor(255, 255, 255);
        pdf.setFontSize(20);
        pdf.setFont('helvetica', 'bold');
        pdf.text('TENDER REJECTION REPORT', pageWidth / 2, 25, { align: 'center' });
        
        yPosition = 55;
        pdf.setTextColor(0, 0, 0);

        // Tender Details Section
        pdf.setFontSize(14);
        pdf.setFont('helvetica', 'bold');
        pdf.text('TENDER DETAILS', margin, yPosition);
        yPosition += 10;
        
        pdf.setFontSize(10);
        pdf.setFont('helvetica', 'normal');
        const tenderDetails = [
            `Title: ${tender.title}`,
            `Reference Number: ${tender.reference_number || 'N/A'}`,
            `Organization: ${tender.organization || 'N/A'}`,
            `Department: ${tender.department || 'N/A'}`,
            `Published Date: ${formatDate(tender.published_date)}`,
            `Submission Deadline: ${formatDate(tender.submission_deadline)}`
        ];
        
        tenderDetails.forEach(detail => {
            const lines = pdf.splitTextToSize(detail, maxWidth);
            lines.forEach(line => {
                if (yPosition > 270) {
                    pdf.addPage();
                    yPosition = 20;
                }
                pdf.text(line, margin, yPosition);
                yPosition += 6;
            });
        });

        // Rejection Details Section
        yPosition += 5;
        pdf.setFontSize(14);
        pdf.setFont('helvetica', 'bold');
        pdf.setFillColor(254, 226, 226);
        pdf.rect(margin - 5, yPosition - 7, maxWidth + 10, 10, 'F');
        pdf.text('REJECTION DETAILS', margin, yPosition);
        yPosition += 10;

        pdf.setFontSize(10);
        pdf.setFont('helvetica', 'normal');
        pdf.text(`Status: ${compliance.status}`, margin, yPosition);
        yPosition += 6;
        pdf.text(`Risk Score: ${compliance.risk_score}/100`, margin, yPosition);
        yPosition += 10;

        // Reason Section
        pdf.setFontSize(12);
        pdf.setFont('helvetica', 'bold');
        pdf.text('REASON FOR REJECTION:', margin, yPosition);
        yPosition += 8;

        pdf.setFontSize(10);
        pdf.setFont('helvetica', 'normal');
        const reasonLines = pdf.splitTextToSize(compliance.reasoning, maxWidth);
        reasonLines.forEach(line => {
            if (yPosition > 270) {
                pdf.addPage();
                yPosition = 20;
            }
            pdf.text(line, margin, yPosition);
            yPosition += 6;
        });

        // Policies Section
        if (policiesList.length > 0) {
            yPosition += 5;
            pdf.setFontSize(12);
            pdf.setFont('helvetica', 'bold');
            pdf.text('POLICIES REVIEWED:', margin, yPosition);
            yPosition += 8;

            pdf.setFontSize(9);
            pdf.setFont('helvetica', 'normal');
            policiesList.forEach((policy, idx) => {
                const policyText = `${idx + 1}. ${policy}`;
                const policyLines = pdf.splitTextToSize(policyText, maxWidth - 5);
                policyLines.forEach(line => {
                    if (yPosition > 270) {
                        pdf.addPage();
                        yPosition = 20;
                    }
                    pdf.text(line, margin + 5, yPosition);
                    yPosition += 5;
                });
            });
        }

        // Footer
        yPosition += 10;
        if (yPosition > 260) {
            pdf.addPage();
            yPosition = 20;
        }
        pdf.setFontSize(9);
        pdf.setTextColor(100, 100, 100);
        pdf.text(`Evaluation Date: ${new Date(compliance.created_at).toLocaleString()}`, margin, yPosition);
        yPosition += 5;
        pdf.text('Generated by: Telangana Tender Evaluation System', margin, yPosition);

        // Save PDF
        const fileName = `Tender_Rejection_${tender.reference_number || tender.id}_${Date.now()}.pdf`;
        pdf.save(fileName);

        // Compose email with note about PDF
        const subject = `Tender Rejection Notice - ${tender.reference_number || tender.title}`;
        const body = `Dear Procurement Team,

This is to inform you that the following tender has been REJECTED after evaluation.

A detailed PDF report has been downloaded to your system. Please attach it to this email before sending.

TENDER DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Title: ${tender.title}
Reference Number: ${tender.reference_number || 'N/A'}
Organization: ${tender.organization || 'N/A'}
Department: ${tender.department || 'N/A'}

REJECTION SUMMARY:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Status: ${compliance.status}
Risk Score: ${compliance.risk_score}/100

REASON: ${compliance.reasoning}

PDF Report: ${fileName} (Please attach the downloaded PDF)

EVALUATION DATE: ${new Date(compliance.created_at).toLocaleString()}

Please review this decision and take appropriate action.

Best regards,
Telangana Tender Evaluation System`;

        // Show notification about PDF download
        setTimeout(() => {
            setNotification({
                show: true,
                message: `PDF report downloaded as ${fileName}. Please attach it to the email.`,
                type: 'success'
            });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
        }, 500);

        // Open Gmail compose window
        const gmailUrl = `https://mail.google.com/mail/?view=cm&fs=1&to=pamedipagaraphel@gmail.com&su=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
        window.open(gmailUrl, '_blank');
    };

    const formatDate = (dateString) => {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleDateString('en-IN', {
            day: '2-digit',
            month: 'long',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const getDocumentIcon = (type) => {
        const icons = {
            'NIT': 'bx bxs-file-doc',
            'Corrigendum': 'bx bxs-edit',
            'Amendment': 'bx bxs-paste',
            'BOQ': 'bx bxs-spreadsheet',
            'Technical Specification': 'bx bxs-component',
        };
        return icons[type] || 'bx bxs-file';
    };

    const getComplianceBadge = (status) => {
        const styles = {
            'ACCEPT': 'bg-green-100 text-green-800 border-green-200',
            'REJECT': 'bg-red-100 text-red-800 border-red-200',
            'NEEDS_REVIEW': 'bg-yellow-100 text-yellow-800 border-yellow-200',
        };
        return styles[status] || 'bg-gray-100 text-gray-800';
    };

    if (loading) {
        return (
            <div className="flex justify-center items-center h-64">
                <div className="loading-spinner"></div>
            </div>
        );
    }

    if (!tender) {
        return (
            <div className="text-center py-12">
                <p className="text-xl text-gray-600">Tender not found</p>
                <Link to="/tenders" className="text-primary-600 hover:text-primary-700 mt-4 inline-block">
                    ← Back to Tenders
                </Link>
            </div>
        );
    }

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
            <Link
                to="/tenders"
                className="inline-flex items-center text-primary-600 hover:text-primary-700 font-medium"
            >
                <i className='bx bx-arrow-back mr-2'></i> Back to Tenders
            </Link>

            {/* Header */}
            <div className="card p-6">
                <div className="flex justify-between items-start mb-4">
                    <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                            <span className="badge badge-info font-mono">{tender.tender_id}</span>
                            <StatusBadge status={tender.status} />
                        </div>
                        <h1 className="text-2xl font-bold text-gray-900">{tender.title}</h1>
                    </div>
                </div>

                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mt-4">
                    <p className="text-sm text-yellow-800">
                        <i className='bx bx-info-circle mr-1'></i>
                        <strong>Note:</strong> This is reference data. For official information and bid submission, visit the
                        <a
                            href={tender.detail_url || 'https://tender.telangana.gov.in/'}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="underline ml-1 font-semibold"
                        >
                            official Telangana eProcurement portal
                        </a>
                    </p>
                </div>
            </div>

            {/* Information */}
            <div className="grid md:grid-cols-2 gap-6">
                <div className="card p-6">
                    <h2 className="text-lg font-bold text-primary-900 mb-4 flex items-center">
                        <i className='bx bxs-info-circle mr-2'></i> Tender Information
                    </h2>
                    <div className="space-y-3">
                        <InfoRow label="Department" value={tender.department || 'N/A'} />
                        <InfoRow label="Organization" value={tender.organization || 'N/A'} />
                        <InfoRow label="Location" value={tender.location || 'N/A'} />
                        <InfoRow label="Estimated Value" value={tender.tender_value || 'Not specified'} />
                    </div>
                </div>

                <div className="card p-6">
                    <h2 className="text-lg font-bold text-primary-900 mb-4 flex items-center">
                        <i className='bx bxs-calendar mr-2'></i> Important Dates
                    </h2>
                    <div className="space-y-3">
                        <InfoRow label="Published Date" value={formatDate(tender.publish_date)} />
                        <InfoRow label="Closing Date" value={formatDate(tender.close_date)} />
                        <InfoRow label="Last Updated" value={formatDate(tender.last_updated)} />
                    </div>
                </div>
            </div>

            {/* Documents */}
            <div className="card p-6">
                <h2 className="text-lg font-bold text-primary-900 mb-4 flex items-center">
                    <i className='bx bxs-file mr-2'></i> Tender Documents
                </h2>
                {tender.documents && tender.documents.length > 0 ? (
                    <div className="grid md:grid-cols-2 gap-3">
                        {tender.documents.map((doc) => (
                            <a
                                key={doc.id}
                                href={doc.document_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="flex items-center space-x-3 p-4 border border-gray-200 rounded-lg hover:border-primary-300 hover:bg-primary-50 transition-all group"
                            >
                                <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center text-primary-600 group-hover:bg-primary-200 transition-colors">
                                    <i className={`${getDocumentIcon(doc.document_type)} text-2xl`}></i>
                                </div>
                                <div className="flex-1">
                                    <p className="font-medium text-gray-900 group-hover:text-primary-700">
                                        {doc.document_name}
                                    </p>
                                    <p className="text-xs text-gray-500 mt-1">{doc.document_type}</p>
                                </div>
                                <i className='bx bx-link-external text-gray-400 group-hover:text-primary-600'></i>
                            </a>
                        ))}
                    </div>
                ) : (
                    <div className="text-center py-8 text-gray-500 border-2 border-dashed border-gray-200 rounded-lg">
                        <i className='bx bx-file-blank text-5xl mb-3 text-gray-300'></i>
                        <p>No documents available</p>
                    </div>
                )}
            </div>

            {/* AI Screening Section */}
            <div className="card p-6 border-2 border-primary-100 bg-primary-50/20">
                <div className="flex justify-between items-center mb-6">
                    <h2 className="text-xl font-bold text-gray-900 flex items-center">
                        <i className='bx bxs-brain text-2xl mr-2 text-primary-700'></i> Evaluate
                    </h2>
                </div>

                {!compliance && !screening && (
                    <div className="text-center py-6 border-2 border-dashed border-primary-200 rounded-xl bg-white">
                        <i className='bx bx-analyse text-5xl text-primary-300 mb-4'></i>
                        <p className="text-gray-600 mb-6 max-w-lg mx-auto">
                            Analyze this tender against internal policies, extract risk factors, and get a compliance score using our advanced AI agent.
                        </p>
                        <button
                            onClick={handleScreening}
                            className="px-6 py-3 bg-primary-700 hover:bg-primary-800 text-white rounded-lg font-semibold shadow-md hover:shadow-lg transform hover:-translate-y-0.5 transition-all flex items-center mx-auto"
                        >
                            <i className='bx bx-play-circle mr-2 text-xl'></i> Evaluate Tender
                        </button>
                    </div>
                )}

                {screening && (
                    <div className="py-8 text-center space-y-4">
                        <div className="loading-spinner w-12 h-12 mx-auto border-4"></div>
                        <p className="text-lg font-medium text-primary-800 animate-pulse flex justify-center items-center gap-2">
                            {[
                                "Fetching Internal Policy Database...",
                                "Analyzing Tender Requirements...",
                                "Checking Financial & Technical Eligibility...",
                                "Generating AI Decision..."
                            ][Math.min(screeningStep, 3)]}
                        </p>
                        <div className="w-full max-w-md mx-auto bg-gray-200 rounded-full h-2.5">
                            <div
                                className="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                                style={{ width: `${Math.min(((screeningStep + 1) / 4) * 100, 100)}%` }}
                            ></div>
                        </div>
                    </div>
                )}

                {compliance && !screening && (
                    <div className={`rounded-xl p-6 border ${compliance.status === 'ACCEPT' ? 'bg-green-50 border-green-200' :
                        compliance.status === 'REJECT' ? 'bg-red-50 border-red-200' :
                            'bg-yellow-50 border-yellow-200'
                        }`}>
                        <div className="flex justify-between items-start">
                            <div>
                                <span className={`px-3 py-1 rounded-full text-sm font-bold border ${getComplianceBadge(compliance.status)}`}>
                                    {compliance.status}
                                </span>
                                <p className="mt-3 text-gray-800 text-lg leading-relaxed">
                                    {compliance.reasoning}
                                </p>
                            </div>
                            <div className="text-right">
                                <div className="text-sm text-gray-500 mb-1">Risk Score</div>
                                <div className={`text-2xl font-bold ${compliance.risk_score > 70 ? 'text-red-600' :
                                    compliance.risk_score > 30 ? 'text-yellow-600' :
                                        'text-green-600'
                                    }`}>
                                    {compliance.risk_score}/100
                                </div>
                            </div>
                        </div>

                        {compliance.matched_policies && (
                            <div className="mt-4 pt-4 border-t border-gray-200/50">
                                <p className="text-sm font-semibold text-gray-700 mb-2">Policies Referenced:</p>
                                <div className="flex flex-wrap gap-2">
                                    {(() => {
                                        try {
                                            const policies = JSON.parse(compliance.matched_policies || '[]');
                                            return policies.map((policy, idx) => (
                                                <span key={idx} className="px-2 py-1 bg-white border border-gray-200 rounded text-xs text-gray-600 font-mono">
                                                    {policy}
                                                </span>
                                            ));
                                        } catch (e) {
                                            return <span className="text-xs text-red-500">Error parsing policies</span>;
                                        }
                                    })()}
                                </div>
                            </div>
                        )}
                        
                        {compliance.status === 'REJECT' && (
                            <div className="mt-4 pt-4 border-t border-gray-200/50">
                                <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-3">
                                    <p className="text-sm text-blue-800 flex items-center gap-2">
                                        <i className='bx bxs-envelope text-lg'></i>
                                        <strong>Email Notification:</strong> Rejection report sent to pamedipagaraphel@gmail.com
                                    </p>
                                </div>
                                <div className="text-center">
                                    <button
                                        onClick={handleSendToGmail}
                                        className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg text-sm font-medium inline-flex items-center gap-2"
                                    >
                                        <i className='bx bxl-gmail text-lg'></i>
                                        Send to Gmail
                                    </button>
                                </div>
                            </div>
                        )}

                        <div className="mt-4 text-right text-xs text-gray-400">
                            Evaluated on: {new Date(compliance.created_at).toLocaleString()}
                        </div>
                        
                        {compliance.status === 'NEEDS_REVIEW' && compliance.reasoning.includes('failed') && (
                            <div className="mt-4 text-center">
                                <button
                                    onClick={handleScreening}
                                    className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg text-sm font-medium"
                                >
                                    <i className='bx bx-refresh mr-2'></i>Retry Evaluation
                                </button>
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* Official Link */}
            {tender.detail_url && (
                <div className="text-center">
                    <a
                        href={tender.detail_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="btn btn-primary inline-flex items-center"
                    >
                        View on Official Portal
                        <svg className="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                        </svg>
                    </a>
                </div>
            )}
        </div>
    );
}

function InfoRow({ label, value }) {
    return (
        <div className="flex justify-between py-2 border-b border-gray-100">
            <span className="text-gray-600 font-medium">{label}:</span>
            <span className="text-gray-900 text-right">{value}</span>
        </div>
    );
}

function StatusBadge({ status }) {
    const config = {
        OPEN: { color: 'badge-success', label: 'OPEN' },
        CLOSED: { color: 'badge-danger', label: 'CLOSED' },
        CANCELLED: { color: 'bg-gray-100 text-gray-800', label: 'CANCELLED' },
    };

    const badge = config[status] || config.OPEN;

    return (
        <span className={`badge ${badge.color}`}>
            {badge.label}
        </span>
    );
}
