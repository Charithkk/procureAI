import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ingestionAPI } from '../services/api';

export default function UploadTender() {
    const navigate = useNavigate();
    const [file, setFile] = useState(null);
    const [tenderName, setTenderName] = useState('');
    const [uploading, setUploading] = useState(false);
    const [dragActive, setDragActive] = useState(false);
    const [notification, setNotification] = useState({ show: false, message: '', type: '' });

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            const droppedFile = e.dataTransfer.files[0];
            if (droppedFile.type === 'application/pdf') {
                setFile(droppedFile);
            } else {
                setNotification({ show: true, message: 'Please upload a PDF file', type: 'error' });
                setTimeout(() => setNotification({ show: false, message: '', type: '' }), 3000);
            }
        }
    };

    const handleFileSelect = (e) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
        }
    };

    const handleUpload = async () => {
        if (!file) {
            setNotification({ show: true, message: 'Please select a file', type: 'error' });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 3000);
            return;
        }

        setUploading(true);
        try {
            const response = await ingestionAPI.ingestTender(file, tenderName || null);
            setNotification({ show: true, message: 'Tender uploaded and processed successfully!', type: 'success' });
            setTimeout(() => {
                if (response.data.tender_id) {
                    navigate(`/tenders/${response.data.tender_id}`);
                } else {
                    navigate('/tenders');
                }
            }, 1000);
        } catch (error) {
            console.error('Error uploading tender:', error);
            setNotification({ show: true, message: 'Error uploading tender. See console for details.', type: 'error' });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="max-w-3xl mx-auto space-y-6">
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
            {/* Header */}
            <div className="text-center">
                <h1 className="text-3xl font-bold text-gray-900 mb-2">Upload New Tender</h1>
                <p className="text-gray-600">
                    Upload a tender PDF document to extract information and start evaluation
                </p>
            </div>

            {/* Upload Card */}
            <div className="card p-8 space-y-6">
                {/* Tender Name (Optional) */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                        Tender Name (Optional)
                    </label>
                    <input
                        type="text"
                        value={tenderName}
                        onChange={(e) => setTenderName(e.target.value)}
                        placeholder="Will be auto-extracted from PDF if not provided"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                    />
                    <p className="text-sm text-gray-500 mt-1">
                        If not provided, the AI will extract the tender name from the PDF
                    </p>
                </div>

                {/* File Upload */}
                <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                        Tender Document (PDF)
                    </label>

                    <div
                        className={`relative border-2 border-dashed rounded-xl p-12 text-center transition-all ${dragActive
                                ? 'border-primary-500 bg-primary-50'
                                : 'border-gray-300 hover:border-primary-400'
                            }`}
                        onDragEnter={handleDrag}
                        onDragLeave={handleDrag}
                        onDragOver={handleDrag}
                        onDrop={handleDrop}
                    >
                        <input
                            type="file"
                            accept=".pdf"
                            onChange={handleFileSelect}
                            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                            disabled={uploading}
                        />

                        {file ? (
                            <div className="space-y-3">
                                <div className="text-6xl">📄</div>
                                <div>
                                    <p className="text-lg font-semibold text-gray-900">{file.name}</p>
                                    <p className="text-sm text-gray-600">
                                        {(file.size / 1024 / 1024).toFixed(2)} MB
                                    </p>
                                </div>
                                <button
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        setFile(null);
                                    }}
                                    className="text-sm text-red-600 hover:text-red-700 font-medium"
                                >
                                    Remove file
                                </button>
                            </div>
                        ) : (
                            <div className="space-y-3">
                                <div className="text-6xl">📤</div>
                                <div>
                                    <p className="text-lg font-semibold text-gray-900">
                                        Drop your PDF here, or click to browse
                                    </p>
                                    <p className="text-sm text-gray-600 mt-1">
                                        Maximum file size: 50MB
                                    </p>
                                </div>
                            </div>
                        )}
                    </div>
                </div>

                {/* Upload Button */}
                <div className="flex justify-end space-x-3">
                    <button
                        onClick={() => navigate('/tenders')}
                        className="btn btn-secondary"
                        disabled={uploading}
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleUpload}
                        disabled={!file || uploading}
                        className="btn btn-primary"
                    >
                        {uploading ? (
                            <>
                                <div className="loading-spinner mr-2"></div>
                                Processing...
                            </>
                        ) : (
                            <>
                                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                                </svg>
                                Upload & Process
                            </>
                        )}
                    </button>
                </div>
            </div>

            {/* Info Section */}
            <div className="card p-6 bg-blue-50 border border-blue-200">
                <h3 className="font-semibold text-blue-900 mb-3">What happens next?</h3>
                <ol className="space-y-2 text-sm text-blue-800">
                    <li className="flex items-start">
                        <span className="font-bold mr-2">1.</span>
                        <span>The AI will extract structured information from your PDF (tender name, requirements, clauses)</span>
                    </li>
                    <li className="flex items-start">
                        <span className="font-bold mr-2">2.</span>
                        <span>You can then upload bid PDFs from vendors</span>
                    </li>
                    <li className="flex items-start">
                        <span className="font-bold mr-2">3.</span>
                        <span>Run the AI evaluation to check compliance, detect fraud, and assess risks</span>
                    </li>
                    <li className="flex items-start">
                        <span className="font-bold mr-2">4.</span>
                        <span>Get audit-ready reports with transparent explanations for every decision</span>
                    </li>
                </ol>
            </div>
        </div>
    );
}
