import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { tenderAPI } from '../services/api';
import 'boxicons/css/boxicons.min.css';

export default function BidsList() {
    const { tenderId } = useParams();
    const [loading, setLoading] = useState(true);
    const [evaluating, setEvaluating] = useState(false);
    const [tenderData, setTenderData] = useState(null);
    const [error, setError] = useState(null);
    const [sharingEmail, setSharingEmail] = useState(false);
    const [expandedProposals, setExpandedProposals] = useState({});
    const [showPdfModal, setShowPdfModal] = useState(false);
    const [selectedBidForPdf, setSelectedBidForPdf] = useState(null);
    const [evaluationSteps, setEvaluationSteps] = useState([]);
    const [showWorkflow, setShowWorkflow] = useState(false);
    const [notification, setNotification] = useState({ show: false, message: '', type: '' });

    useEffect(() => {
        const resetAndFetchBids = async () => {
            try {
                // Reset evaluations first
                await tenderAPI.resetBidEvaluations(tenderId);
                // Then fetch bids
                await fetchBids();
            } catch (err) {
                console.error('Reset failed, fetching bids anyway:', err);
                await fetchBids();
            }
        };
        
        resetAndFetchBids();
    }, [tenderId]);

    const fetchBids = async () => {
        try {
            setLoading(true);
            const response = await tenderAPI.getTenderBids(tenderId);
            setTenderData(response.data);
            setError(null);
        } catch (err) {
            setError('Failed to load bids');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleEvaluate = async () => {
        try {
            setEvaluating(true);
            setShowWorkflow(true);
            
            // Simulate workflow steps
            const steps = [
                'Compliance Agent: Validating requirements',
                'Risk Agent: Analyzing bidder credentials',
                'Scoring Agent: Computing financial scores',
                'Evaluation Agent: Assessing technical proposals',
                'Orchestrator: Finalizing rankings'
            ];
            
            // Show steps progressively (5 seconds total)
            for (let i = 0; i < steps.length; i++) {
                setEvaluationSteps(prev => [...prev, { step: steps[i], status: 'in-progress' }]);
                await new Promise(resolve => setTimeout(resolve, 1000)); // 1 second per step = 5 seconds total
                setEvaluationSteps(prev => 
                    prev.map((s, idx) => idx === i ? { ...s, status: 'completed' } : s)
                );
            }
            
            const response = await tenderAPI.evaluateBids(tenderId);
            
            // Trigger dashboard refresh
            localStorage.setItem('tender_updated', Date.now().toString());
            window.dispatchEvent(new Event('tenderUpdated'));
            
            setNotification({
                show: true,
                message: 'Bid evaluation completed successfully!',
                type: 'success'
            });
            
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 3000);
            fetchBids(); // Refresh data
        } catch (err) {
            setNotification({
                show: true,
                message: 'Evaluation failed: ' + (err.response?.data?.detail || 'Unknown error'),
                type: 'error'
            });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
            console.error(err);
        } finally {
            setEvaluating(false);
            setTimeout(() => {
                setShowWorkflow(false);
                setEvaluationSteps([]);
            }, 2000);
        }
    };

    const getRankBadgeColor = (rank) => {
        if (rank === 1) return 'bg-[#7A8C5D] text-white';
        if (rank === 2) return 'bg-[#8B9B6C] text-white';
        if (rank === 3) return 'bg-[#6B7C4E] text-white';
        return 'bg-gray-300 text-gray-700';
    };

    const getScoreColor = (score) => {
        if (score >= 80) return 'text-[#7A8C5D]';
        if (score >= 60) return 'text-[#8B9B6C]';
        return 'text-[#5C6D40]';
    };

    const toggleProposal = (bidId) => {
        setExpandedProposals(prev => ({
            ...prev,
            [bidId]: !prev[bidId]
        }));
    };

    const handleEmailShare = async () => {
        try {
            setSharingEmail(true);
            const response = await tenderAPI.shareEvaluationEmail(tenderId);
            setNotification({
                show: true,
                message: 'Evaluation results sent successfully to ' + response.data.recipient,
                type: 'success'
            });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 3000);
        } catch (err) {
            setNotification({
                show: true,
                message: 'Failed to send email: ' + (err.response?.data?.detail || 'Unknown error'),
                type: 'error'
            });
            setTimeout(() => setNotification({ show: false, message: '', type: '' }), 5000);
            console.error(err);
        } finally {
            setSharingEmail(false);
        }
    };

    const handleViewPdf = (bid) => {
        setSelectedBidForPdf(bid);
        setShowPdfModal(true);
    };

    const handleClosePdfModal = () => {
        setShowPdfModal(false);
        setSelectedBidForPdf(null);
    };

    const generatePdfContent = (bid) => {
        return `
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    body { font-family: Arial, sans-serif; padding: 40px; line-height: 1.6; }
                    .header { text-align: center; border-bottom: 3px solid #007bff; padding-bottom: 20px; margin-bottom: 30px; }
                    .header h1 { color: #007bff; margin: 0; }
                    .section { margin-bottom: 25px; }
                    .section h2 { color: #333; border-left: 4px solid #007bff; padding-left: 10px; }
                    .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 20px 0; }
                    .info-item { background: #f8f9fa; padding: 15px; border-radius: 5px; }
                    .info-label { font-weight: bold; color: #666; font-size: 12px; }
                    .info-value { color: #333; font-size: 16px; margin-top: 5px; }
                    .proposal-text { background: white; border: 1px solid #ddd; padding: 20px; border-radius: 5px; white-space: pre-wrap; }
                    .scores { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 20px 0; }
                    .score-card { background: #e7f3ff; border: 2px solid #007bff; padding: 15px; border-radius: 8px; text-align: center; }
                    .score-value { font-size: 36px; font-weight: bold; color: #007bff; }
                    .score-label { font-size: 12px; color: #666; margin-top: 5px; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>Technical Proposal Document</h1>
                    <p><strong>Tender:</strong> ${tenderData?.tender_title || 'N/A'}</p>
                </div>
                
                <div class="section">
                    <h2>Bidder Information</h2>
                    <div class="info-grid">
                        <div class="info-item">
                            <div class="info-label">Company Name</div>
                            <div class="info-value">${bid.bidder_company}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Bidder Name</div>
                            <div class="info-value">${bid.bidder_name}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Experience</div>
                            <div class="info-value">${bid.experience_years} years</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Similar Projects</div>
                            <div class="info-value">${bid.similar_projects}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Financial Bid</div>
                            <div class="info-value" style="color: #28a745; font-weight: bold;">${bid.financial_bid}</div>
                        </div>
                        ${bid.bidder_email ? `
                        <div class="info-item">
                            <div class="info-label">Email</div>
                            <div class="info-value">${bid.bidder_email}</div>
                        </div>
                        ` : ''}
                    </div>
                </div>
                
                ${bid.is_evaluated === 'YES' ? `
                <div class="section">
                    <h2>Evaluation Scores</h2>
                    <div class="scores">
                        <div class="score-card">
                            <div class="score-value">${bid.financial_score}</div>
                            <div class="score-label">Financial Score</div>
                        </div>
                        <div class="score-card">
                            <div class="score-value">${bid.technical_score}</div>
                            <div class="score-label">Technical Score</div>
                        </div>
                        <div class="score-card" style="background: #fff3cd; border-color: #ffc107;">
                            <div class="score-value" style="color: #856404;">${bid.overall_score}</div>
                            <div class="score-label">Overall Score</div>
                        </div>
                    </div>
                    ${bid.recommendation ? `<p><strong>AI Recommendation:</strong> ${bid.recommendation}</p>` : ''}
                </div>
                ` : ''}
                
                <div class="section">
                    <h2>Technical Proposal</h2>
                    <div class="proposal-text">${bid.technical_proposal}</div>
                </div>
            </body>
            </html>
        `;
    };

    const handleEmailBidder = (bid) => {
        // Generate personalized recommendations and feedback
        let personalizedContent = '';
        
        if (bid.is_evaluated === 'YES') {
            const isWinner = bid.rank === 1;
            const isTopThree = bid.rank <= 3;
            
            // Generate score analysis
            const financialFeedback = bid.financial_score >= 80 ? 'Excellent competitive pricing' : 
                                     bid.financial_score >= 60 ? 'Good pricing but could be more competitive' : 
                                     'Financial bid appears high relative to other submissions';
            
            const technicalFeedback = bid.technical_score >= 80 ? 'Strong technical capability demonstrated' : 
                                     bid.technical_score >= 60 ? 'Adequate technical proposal with room for improvement' : 
                                     'Technical proposal needs significant enhancement';
            
            const overallFeedback = bid.overall_score >= 80 ? 'Outstanding overall performance' : 
                                   bid.overall_score >= 60 ? 'Good overall bid but competitive pressure was high' : 
                                   'Overall bid did not meet competitive standards';
            
            // Winner or runner-up
            if (isWinner) {
                personalizedContent = `

🎉 CONGRATULATIONS! Your bid has been SELECTED as the WINNER! 🎉

Your company demonstrated exceptional quality across all evaluation criteria, making you the top choice for this tender.

EVALUATION SUMMARY:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Financial Score: ${bid.financial_score}/100 - ${financialFeedback}
✅ Technical Score: ${bid.technical_score}/100 - ${technicalFeedback}
✅ Overall Score: ${bid.overall_score}/100 - ${overallFeedback}
🏆 Final Rank: #${bid.rank} (WINNER)

${bid.recommendation ? `AI RECOMMENDATION:
${bid.recommendation}
` : ''}
NEXT STEPS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Our procurement team will contact you within 2-3 business days
2. Please prepare the required documentation for contract signing
3. Attend the contract negotiation meeting (date to be confirmed)
4. Submit final compliance documents
5. Begin work after contract execution

We look forward to a successful partnership with ${bid.bidder_company}!`;
            } else if (isTopThree) {
                // Runner-up feedback
                const winner = tenderData?.bids?.find(b => b.rank === 1);
                const scoreDiff = winner ? (winner.overall_score - bid.overall_score).toFixed(1) : '0';
                
                personalizedContent = `

Thank you for your strong bid submission. While your proposal was competitive, another bidder was selected.

EVALUATION SUMMARY:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Financial Score: ${bid.financial_score}/100 - ${financialFeedback}
📊 Technical Score: ${bid.technical_score}/100 - ${technicalFeedback}
📊 Overall Score: ${bid.overall_score}/100 - ${overallFeedback}
📍 Final Rank: #${bid.rank} out of ${tenderData?.total_bids || 'N/A'} bids
${winner ? `📉 Gap from Winner: ${scoreDiff} points` : ''}

${bid.recommendation ? `EVALUATOR FEEDBACK:
${bid.recommendation}
` : ''}
AREAS OF STRENGTH:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
${bid.financial_score >= 70 ? '✓ Competitive financial proposal' : ''}
${bid.technical_score >= 70 ? '✓ Strong technical capabilities' : ''}
${bid.experience_years >= 10 ? '✓ Substantial industry experience (' + bid.experience_years + ' years)' : ''}
${bid.similar_projects >= 15 ? '✓ Extensive project portfolio (' + bid.similar_projects + ' similar projects)' : ''}

RECOMMENDATIONS FOR FUTURE BIDS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
${bid.financial_score < 70 ? '• Consider refining your pricing strategy to be more competitive while maintaining quality' : ''}
${bid.technical_score < 70 ? '• Enhance technical proposal with more detailed methodology and execution plans' : ''}
${bid.technical_score < 70 ? '• Include case studies of successfully completed similar projects' : ''}
${bid.experience_years < 10 ? '• Highlight any specialized expertise or certifications to offset experience gap' : ''}
${bid.similar_projects < 10 ? '• Document your project portfolio more comprehensively with measurable outcomes' : ''}
• Provide references from previous government contracts
• Include risk mitigation strategies in your proposal

We value your participation and encourage you to bid on future tenders. You were very competitive!`;
            } else {
                // Did not place in top 3 - constructive feedback
                personalizedContent = `

Thank you for your bid submission. After careful evaluation, we have selected another bidder for this project.

EVALUATION SUMMARY:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Financial Score: ${bid.financial_score}/100 - ${financialFeedback}
📊 Technical Score: ${bid.technical_score}/100 - ${technicalFeedback}
📊 Overall Score: ${bid.overall_score}/100 - ${overallFeedback}
📍 Final Rank: #${bid.rank} out of ${tenderData?.total_bids || 'N/A'} bids

${bid.recommendation ? `EVALUATOR FEEDBACK:
${bid.recommendation}
` : ''}
DETAILED ANALYSIS & IMPROVEMENT AREAS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. FINANCIAL COMPETITIVENESS (Score: ${bid.financial_score}/100):
${bid.financial_score < 60 ? `   ⚠ Your financial bid of ${bid.financial_bid} was significantly higher than competitors
   💡 Recommendation: Review your cost structure and optimize pricing without compromising quality
   💡 Consider partnering with local suppliers to reduce costs
   💡 Explore economies of scale for materials and labor` : 
   bid.financial_score < 80 ? `   ℹ Your pricing was reasonable but not the most competitive
   💡 Recommendation: Fine-tune pricing strategy to balance profitability with competitiveness` : 
   `   ✓ Your pricing was very competitive - this was a strength`}

2. TECHNICAL PROPOSAL (Score: ${bid.technical_score}/100):
${bid.technical_score < 60 ? `   ⚠ Technical proposal lacked sufficient detail and clarity
   💡 Recommendation: Provide comprehensive technical methodology
   💡 Include detailed execution plans with timelines and milestones
   💡 Demonstrate understanding of project requirements with specific solutions
   💡 Add technical drawings, charts, or diagrams where applicable
   💡 Highlight any proprietary technologies or innovative approaches` : 
   bid.technical_score < 80 ? `   ℹ Technical proposal was adequate but could be strengthened
   💡 Recommendation: Add more depth to your technical approach
   💡 Include risk mitigation strategies and quality assurance processes
   💡 Provide detailed project management methodology` : 
   `   ✓ Strong technical proposal - well-structured and comprehensive`}

3. EXPERIENCE & QUALIFICATIONS (${bid.experience_years} years, ${bid.similar_projects} projects):
${bid.experience_years < 5 || bid.similar_projects < 5 ? `   ⚠ Limited track record in similar projects
   💡 Recommendation: Build portfolio with smaller projects first
   💡 Consider joint ventures with more experienced firms
   💡 Obtain relevant certifications (ISO, quality standards)
   💡 Document all completed work with photos and measurable outcomes` : 
   bid.experience_years < 15 || bid.similar_projects < 20 ? `   ℹ Good experience base but competitors had more extensive portfolios
   💡 Recommendation: Emphasize quality over quantity in project descriptions
   💡 Include client testimonials and references
   💡 Highlight any award-winning or flagship projects` : 
   `   ✓ Excellent experience portfolio - this was a strong point`}

ACTIONABLE STEPS FOR FUTURE SUCCESS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Attend pre-bid meetings to better understand evaluation criteria
□ Request debriefing session to get detailed feedback on this bid
□ Invest in proposal development training for your team
□ Study winning bids (when made public) to understand best practices
□ Build relationships with procurement officials (ethically)
□ Enhance your technical writing capabilities
□ Document all projects thoroughly for future reference
□ Consider hiring a bid consultant for high-value tenders

We appreciate your interest and strongly encourage you to participate in future tenders. Every bid is a learning opportunity!`;
            }
        } else {
            // Not yet evaluated
            personalizedContent = `

Your bid has been successfully received and is currently under evaluation.

BID DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Company: ${bid.bidder_company}
Financial Bid: ${bid.financial_bid}
Experience: ${bid.experience_years} years
Similar Projects: ${bid.similar_projects}

EVALUATION TIMELINE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ Bid received and logged
⏳ Under evaluation (current stage)
⏳ Scoring and ranking
⏳ Final decision and notification

You will receive detailed results once the evaluation is complete, including:
• Comprehensive scoring across all criteria
• Your ranking among all bidders
• Personalized recommendations for improvement
• Next steps if selected`;
        }

        const subject = encodeURIComponent(`${bid.rank === 1 ? '🎉 WINNER' : 'Evaluation Results'} - ${tenderData?.tender_title || 'Tender'}`);
        const body = encodeURIComponent(`Dear ${bid.bidder_name},${personalizedContent}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CONTACT INFORMATION:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
For any questions or clarifications, please contact:
📧 Email: procurement@telangana.gov.in
📞 Phone: [Contact Number]
🌐 Portal: [Tender Portal URL]

Thank you for your participation in the procurement process.

Best regards,
Telangana State Procurement Team
Government of Telangana`);
        
        const gmailUrl = `https://mail.google.com/mail/?view=cm&fs=1&to=${bid.bidder_email || ''}&su=${subject}&body=${body}`;
        window.open(gmailUrl, '_blank');
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
                    <p className="mt-4 text-gray-600">Loading bids...</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="bg-[#F5F7F0] border border-[#D4DACC] rounded-lg p-6 text-center">
                <i className='bx bx-error-circle text-5xl text-[#6B7C4E] mb-4'></i>
                <p className="text-[#4D5E31] text-lg">{error}</p>
                <button
                    onClick={fetchBids}
                    className="mt-4 px-4 py-2 bg-[#6B7C4E] text-white rounded-lg hover:bg-[#556338]"
                >
                    Retry
                </button>
            </div>
        );
    }

    return (
        <div className="max-w-7xl mx-auto space-y-6">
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

            {/* Workflow Modal */}
            {showWorkflow && (
                <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
                    <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl p-8 border-4 border-[#7A8C5D]">
                        <div className="text-center mb-6">
                            <div className="bg-[#E8EDE0] rounded-full w-20 h-20 mx-auto mb-4 flex items-center justify-center">
                                <i className='bx bx-brain text-4xl text-[#6B7C4E] animate-pulse'></i>
                            </div>
                            <h3 className="text-2xl font-extrabold text-gray-900 mb-2">AI Evaluation in Progress</h3>
                            <p className="text-gray-600">Analyzing bids using advanced AI algorithms</p>
                        </div>
                        
                        <div className="space-y-3">
                            {evaluationSteps.map((step, index) => (
                                <div key={index} className="flex items-center space-x-4 bg-[#F5F7F0] rounded-lg p-4 border border-[#D4DACC]">
                                    {step.status === 'completed' ? (
                                        <i className='bx bx-check-circle text-2xl text-[#7A8C5D]'></i>
                                    ) : (
                                        <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-[#7A8C5D]"></div>
                                    )}
                                    <span className="font-medium text-gray-800">{step.step}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            )}
            {/* Header */}
            <div className="bg-white rounded-xl shadow p-8 border border-[#D4DACC]">
                <Link
                    to="/evaluated-tenders"
                    className="text-[#6B7C4E] text-sm font-medium mb-4 inline-flex items-center"
                >
                    <i className='bx bx-arrow-back text-lg mr-1'></i>
                    Back to Tenders
                </Link>
                
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between mt-4 space-y-4 lg:space-y-0">
                    <div className="flex-1">
                        <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center">
                            <i className='bx bx-collection text-[#6B7C4E] mr-3'></i>
                            Bid Evaluation & Ranking
                        </h1>
                        <p className="text-lg text-gray-700 font-medium">{tenderData?.tender_title}</p>
                        
                        {/* Stats Cards */}
                        <div className="flex items-center space-x-4 mt-5">
                            <div className="bg-white rounded-lg px-5 py-3 border-2 border-[#D4DACC]">
                                <div className="flex items-center space-x-3">
                                    <div className="bg-[#E8EDE0] rounded-full p-2">
                                        <i className='bx bx-file text-[#6B7C4E] text-2xl'></i>
                                    </div>
                                    <div>
                                        <p className="text-xs text-gray-500 uppercase tracking-wide">Total Bids</p>
                                        <p className="text-2xl font-bold text-gray-900">{tenderData?.total_bids || 0}</p>
                                    </div>
                                </div>
                            </div>
                            
                            <div className="bg-white rounded-lg px-5 py-3 border-2 border-[#8B9B6C]">
                                <div className="flex items-center space-x-3">
                                    <div className="bg-[#E8EDE0] rounded-full p-2">
                                        <i className='bx bx-check-circle text-[#7A8C5D] text-2xl'></i>
                                    </div>
                                    <div>
                                        <p className="text-xs text-gray-500 uppercase tracking-wide">Evaluated</p>
                                        <p className="text-2xl font-bold text-[#7A8C5D]">{tenderData?.evaluated_bids || 0}</p>
                                    </div>
                                </div>
                            </div>
                            
                            {tenderData?.evaluated_bids > 0 && (
                                <div className="bg-white rounded-lg px-5 py-3 border-2 border-[#7A8C5D]">
                                    <div className="flex items-center space-x-3">
                                        <div className="bg-[#E8EDE0] rounded-full p-2">
                                            <i className='bx bx-trending-up text-[#7A8C5D] text-2xl'></i>
                                        </div>
                                        <div>
                                            <p className="text-xs text-gray-500 uppercase tracking-wide">Completion</p>
                                            <p className="text-2xl font-bold text-[#7A8C5D]">
                                                {Math.round((tenderData.evaluated_bids / tenderData.total_bids) * 100)}%
                                            </p>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                    
                    {/* Action Buttons */}
                    <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
                        {tenderData?.evaluated_bids > 0 && (
                            <button
                                onClick={handleEmailShare}
                                disabled={sharingEmail}
                                className="px-6 py-4 bg-white border-2 border-[#6B7C4E] text-[#6B7C4E] rounded-xl disabled:bg-gray-100 disabled:border-gray-300 disabled:text-gray-400 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                            >
                                {sharingEmail ? (
                                    <>
                                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-current"></div>
                                        <span className="font-semibold">Sending...</span>
                                    </>
                                ) : (
                                    <>
                                        <i className='bx bx-envelope text-2xl group-hover:scale-110 transition-transform'></i>
                                        <span className="font-semibold">Share Results</span>
                                    </>
                                )}
                            </button>
                        )}
                        <button
                            onClick={handleEvaluate}
                            disabled={evaluating}
                            className="px-8 py-4 bg-[#6B7C4E] text-white rounded-xl disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center space-x-2 hover:bg-[#5C6D40] transition-colors"
                        >
                            {evaluating ? (
                                <>
                                    <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
                                    <span className="font-bold text-lg">Evaluating...</span>
                                </>
                            ) : (
                                <>
                                    <i className='bx bx-brain text-2xl group-hover:scale-110 transition-transform'></i>
                                    <span className="font-bold text-lg">
                                        {tenderData?.evaluated_bids > 0 ? 'Re-Evaluate with AI' : 'Start AI Evaluation'}
                                    </span>
                                </>
                            )}
                        </button>
                    </div>
                </div>
            </div>

            {/* Recommended Winner */}
            {tenderData?.recommended_bid && (
                <div className="relative overflow-hidden bg-[#F5F7F0] rounded-xl shadow p-5 border-2 border-[#7A8C5D]">
                    <div className="relative z-10">
                        <div className="flex items-start space-x-4">
                            {/* Trophy Icon */}
                            <div className="flex-shrink-0">
                                <div className="bg-[#7A8C5D] text-white rounded-xl w-14 h-14 flex items-center justify-center shadow">
                                    <i className='bx bx-trophy text-3xl'></i>
                                </div>
                            </div>
                            
                            {/* Winner Details */}
                            <div className="flex-1">
                                <div className="flex items-center space-x-2 mb-2">
                                    <span className="px-3 py-1 bg-[#7A8C5D] text-white text-xs font-bold uppercase rounded-full">
                                        Recommended Winner
                                    </span>
                                    <span className="px-2 py-1 bg-white text-[#7A8C5D] text-xs font-semibold rounded-full border border-[#7A8C5D]">
                                        Rank #1
                                    </span>
                                </div>
                                
                                <h2 className="text-xl font-bold text-gray-900 mb-1">
                                    {tenderData.recommended_bid.bidder_company}
                                </h2>
                                <div className="flex items-center gap-4 text-sm text-gray-600 mb-3">
                                    <span className="flex items-center">
                                        <i className='bx bx-user text-[#6B7C4E] mr-1'></i>
                                        {tenderData.recommended_bid.bidder_name}
                                    </span>
                                    <span className="flex items-center">
                                        <i className='bx bx-rupee text-[#6B7C4E] mr-1'></i>
                                        <strong className="text-[#6B7C4E]">{tenderData.recommended_bid.financial_bid}</strong>
                                    </span>
                                </div>
                                
                                {/* Score Cards */}
                                <div className="grid grid-cols-3 gap-3 mb-3">
                                    <div className="bg-white rounded-lg p-3 border border-[#D4DACC]">
                                        <p className="text-xs text-gray-500 font-medium mb-1">Financial</p>
                                        <p className={`text-2xl font-bold ${getScoreColor(tenderData.recommended_bid.financial_score)}`}>
                                            {tenderData.recommended_bid.financial_score}
                                        </p>
                                    </div>
                                    <div className="bg-white rounded-lg p-3 border border-[#D4DACC]">
                                        <p className="text-xs text-gray-500 font-medium mb-1">Technical</p>
                                        <p className={`text-2xl font-bold ${getScoreColor(tenderData.recommended_bid.technical_score)}`}>
                                            {tenderData.recommended_bid.technical_score}
                                        </p>
                                    </div>
                                    <div className="bg-[#6B7C4E] rounded-lg p-3 text-white">
                                        <p className="text-xs text-white/90 font-medium mb-1">Overall</p>
                                        <p className="text-2xl font-bold text-white">
                                            {tenderData.recommended_bid.overall_score}
                                        </p>
                                    </div>
                                </div>
                                
                                {/* Award Justification */}
                                {tenderData.award_justification && (
                                    <div className="bg-white rounded-lg p-3 border border-[#D4DACC]">
                                        <p className="text-xs font-semibold text-gray-600 mb-1 flex items-center">
                                            <i className='bx bx-bulb text-[#6B7C4E] mr-1'></i>
                                            AI Justification
                                        </p>
                                        <p className="text-sm text-gray-700 leading-relaxed">
                                            {tenderData.award_justification}
                                        </p>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Scoring Methodology */}
            {tenderData?.scoring_methodology && (
                <div className="bg-white rounded-xl shadow p-5 border border-[#D4DACC]">
                    <h2 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
                        <div className="bg-[#E8EDE0] rounded-lg p-2 mr-2">
                            <i className='bx bx-calculator text-xl text-[#6B7C4E]'></i>
                        </div>
                        AI Scoring Methodology
                    </h2>
                    
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
                        {/* Tender Type */}
                        {tenderData.scoring_methodology.tender_type && (
                            <div className="bg-[#F5F7F0] rounded-lg p-3 border border-[#D4DACC]">
                                <p className="text-xs text-gray-500 font-medium mb-1">Tender Type</p>
                                <p className="font-semibold text-gray-900 text-sm">
                                    {tenderData.scoring_methodology.tender_type}
                                </p>
                            </div>
                        )}
                        
                        {/* Scoring Weights */}
                        {tenderData.scoring_methodology.scoring_weights && (
                            <div className="bg-[#F5F7F0] rounded-lg p-3 border border-[#D4DACC] col-span-2">
                                <p className="text-xs text-gray-500 font-medium mb-2">Weighted Criteria</p>
                                <div className="flex items-center justify-around">
                                    <div className="text-center">
                                        <div className="relative inline-flex items-center justify-center w-12 h-12 mb-1">
                                            <svg className="transform -rotate-90 w-12 h-12">
                                                <circle cx="24" cy="24" r="20" stroke="#E8EDE0" strokeWidth="6" fill="none" />
                                                <circle 
                                                    cx="24" cy="24" r="20" 
                                                    stroke="#6B7C4E" 
                                                    strokeWidth="6" 
                                                    fill="none"
                                                    strokeDasharray={`${2 * Math.PI * 20}`}
                                                    strokeDashoffset={`${2 * Math.PI * 20 * (1 - tenderData.scoring_methodology.scoring_weights.financial / 100)}`}
                                                />
                                            </svg>
                                            <span className="absolute text-xs font-bold text-[#6B7C4E]">
                                                {tenderData.scoring_methodology.scoring_weights.financial}%
                                            </span>
                                        </div>
                                        <p className="text-xs font-medium text-gray-700">Financial</p>
                                    </div>
                                    <div className="text-center">
                                        <div className="relative inline-flex items-center justify-center w-12 h-12 mb-1">
                                            <svg className="transform -rotate-90 w-12 h-12">
                                                <circle cx="24" cy="24" r="20" stroke="#E8EDE0" strokeWidth="6" fill="none" />
                                                <circle 
                                                    cx="24" cy="24" r="20" 
                                                    stroke="#7A8C5D" 
                                                    strokeWidth="6" 
                                                    fill="none"
                                                    strokeDasharray={`${2 * Math.PI * 20}`}
                                                    strokeDashoffset={`${2 * Math.PI * 20 * (1 - tenderData.scoring_methodology.scoring_weights.technical / 100)}`}
                                                />
                                            </svg>
                                            <span className="absolute text-xs font-bold text-[#7A8C5D]">
                                                {tenderData.scoring_methodology.scoring_weights.technical}%
                                            </span>
                                        </div>
                                        <p className="text-xs font-medium text-gray-700">Technical</p>
                                    </div>
                                    <div className="text-center">
                                        <div className="relative inline-flex items-center justify-center w-12 h-12 mb-1">
                                            <svg className="transform -rotate-90 w-12 h-12">
                                                <circle cx="24" cy="24" r="20" stroke="#E8EDE0" strokeWidth="6" fill="none" />
                                                <circle 
                                                    cx="24" cy="24" r="20" 
                                                    stroke="#8B9B6C" 
                                                    strokeWidth="6" 
                                                    fill="none"
                                                    strokeDasharray={`${2 * Math.PI * 20}`}
                                                    strokeDashoffset={`${2 * Math.PI * 20 * (1 - tenderData.scoring_methodology.scoring_weights.experience / 100)}`}
                                                />
                                            </svg>
                                            <span className="absolute text-xs font-bold text-[#8B9B6C]">
                                                {tenderData.scoring_methodology.scoring_weights.experience}%
                                            </span>
                                        </div>
                                        <p className="text-xs font-medium text-gray-700">Experience</p>
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                    
                    {/* Key Requirements & Rationale */}
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
                        {/* Key Requirements */}
                        {tenderData.scoring_methodology.key_requirements && tenderData.scoring_methodology.key_requirements.length > 0 && (
                            <div className="bg-[#F5F7F0] rounded-lg p-3 border border-[#D4DACC]">
                                <p className="text-xs font-semibold text-gray-600 mb-2 flex items-center">
                                    <i className='bx bx-list-check text-[#6B7C4E] mr-1'></i>
                                    Key Requirements
                                </p>
                                <ul className="space-y-1">
                                    {tenderData.scoring_methodology.key_requirements.map((req, index) => (
                                        <li key={index} className="flex items-start text-xs text-gray-700">
                                            <i className='bx bx-check text-[#7A8C5D] mr-1 mt-0.5 flex-shrink-0 text-sm'></i>
                                            <span>{req}</span>
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        )}
                        
                        {/* Rationale */}
                        {tenderData.scoring_methodology.rationale && (
                            <div className="bg-[#F5F7F0] rounded-lg p-3 border border-[#D4DACC]">
                                <p className="text-xs font-semibold text-gray-600 mb-2 flex items-center">
                                    <i className='bx bx-bulb text-[#6B7C4E] mr-1'></i>
                                    Rationale
                                </p>
                                <p className="text-xs text-gray-700 leading-relaxed">
                                    {tenderData.scoring_methodology.rationale}
                                </p>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* Bids List */}
            <div className="bg-white rounded-xl shadow overflow-hidden border-2 border-[#D4DACC]">
                <div className="px-7 py-5 bg-[#F5F7F0] border-b-2 border-[#D4DACC]">
                    <h2 className="text-2xl font-extrabold text-gray-900 flex items-center">
                        <div className="bg-white rounded-lg p-2 mr-3 shadow-sm">
                            <i className='bx bx-layer text-2xl text-[#6B7C4E]'></i>
                        </div>
                        All Submitted Bids
                    </h2>
                </div>

                {tenderData?.bids?.length === 0 ? (
                    <div className="p-16 text-center">
                        <div className="bg-[#F5F7F0] rounded-full w-24 h-24 mx-auto mb-4 flex items-center justify-center">
                            <i className='bx bx-folder-open text-5xl text-[#6B7C4E]'></i>
                        </div>
                        <p className="text-gray-700 text-xl font-semibold mb-2">No bids submitted yet</p>
                        <p className="text-gray-500 text-sm">Bids will appear here once submitted</p>
                    </div>
                ) : (
                    <div className="p-6 space-y-3">
                        {tenderData?.bids?.map((bid, index) => (
                            <div
                                key={bid.id}
                                className={`bg-white rounded-xl border-2 ${
                                    bid.rank === 1 
                                        ? 'border-[#7A8C5D]' 
                                        : 'border-[#E8EDE0]'
                                } transition-all duration-200`}
                            >
                                {/* Compact Bid Row */}
                                <div className="flex items-center justify-between p-4">
                                    <div className="flex items-center space-x-4 flex-1">
                                        {/* Rank Badge */}
                                        {bid.rank && (
                                            <div className={`${getRankBadgeColor(bid.rank)} rounded-xl w-14 h-14 flex flex-col items-center justify-center flex-shrink-0 shadow`}>
                                                <span className="text-xs font-semibold opacity-80">Rank</span>
                                                <span className="text-xl font-extrabold">#{bid.rank}</span>
                                            </div>
                                        )}

                                        {/* Company Info */}
                                        <div className="flex-1 min-w-0">
                                            <div className="flex items-center gap-2 mb-1">
                                                <h3 className="text-lg font-bold text-gray-900 truncate">
                                                    {bid.bidder_company}
                                                </h3>
                                                {bid.is_evaluated === 'YES' && (
                                                    <span className="px-2 py-0.5 bg-[#E8EDE0] text-[#4D5E31] text-xs font-semibold rounded-full">
                                                        <i className='bx bx-check-circle mr-0.5'></i>
                                                        Evaluated
                                                    </span>
                                                )}
                                            </div>
                                            <div className="flex items-center space-x-4 text-sm text-gray-600">
                                                <span className="flex items-center">
                                                    <i className='bx bx-user text-[#6B7C4E] mr-1'></i>
                                                    {bid.bidder_name}
                                                </span>
                                                <span className="flex items-center">
                                                    <i className='bx bx-rupee text-[#6B7C4E] mr-1'></i>
                                                    {bid.financial_bid}
                                                </span>
                                            </div>
                                        </div>

                                        {/* Overall Score Badge (if evaluated) */}
                                        {bid.is_evaluated === 'YES' && (
                                            <div className="bg-[#6B7C4E] text-white rounded-xl px-4 py-2 text-center">
                                                <p className="text-xs font-semibold opacity-90">Overall Score</p>
                                                <p className="text-2xl font-extrabold">{bid.overall_score}</p>
                                            </div>
                                        )}
                                    </div>

                                    {/* View Details Button */}
                                    <button
                                        onClick={() => toggleProposal(bid.id)}
                                        className="ml-4 flex items-center space-x-2 px-4 py-2 bg-[#6B7C4E] text-white rounded-lg font-semibold hover:bg-[#5C6D40] transition-colors"
                                    >
                                        <span className="text-sm">Details</span>
                                        <i className={`bx ${expandedProposals[bid.id] ? 'bx-chevron-up' : 'bx-chevron-down'} text-xl`}></i>
                                    </button>
                                </div>

                                {/* Expandable Details Section */}
                                {expandedProposals[bid.id] && (
                                    <div className="border-t-2 border-[#E8EDE0] p-6 bg-[#F5F7F0]">
                                        {/* Bid Info Grid */}
                                        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-5">
                                            <div className="bg-white rounded-lg p-3 border border-[#E8EDE0]">
                                                <div className="flex items-center justify-between">
                                                    <div>
                                                        <p className="text-xs text-gray-500 font-medium mb-1">Bidder Name</p>
                                                        <p className="text-sm text-gray-900 font-semibold">{bid.bidder_name}</p>
                                                    </div>
                                                    <i className='bx bx-user-circle text-2xl text-[#8B9B6C]'></i>
                                                </div>
                                            </div>
                                            <div className="bg-white rounded-lg p-3 border border-[#E8EDE0]">
                                                <div className="flex items-center justify-between">
                                                    <div>
                                                        <p className="text-xs text-gray-500 font-medium mb-1">Financial Bid</p>
                                                        <p className="text-sm text-[#6B7C4E] font-bold">{bid.financial_bid}</p>
                                                    </div>
                                                    <i className='bx bx-rupee text-2xl text-[#6B7C4E]'></i>
                                                </div>
                                            </div>
                                            <div className="bg-white rounded-lg p-3 border border-[#E8EDE0]">
                                                <div className="flex items-center justify-between">
                                                    <div>
                                                        <p className="text-xs text-gray-500 font-medium mb-1">Experience</p>
                                                        <p className="text-sm text-gray-900 font-semibold">{bid.experience_years} years</p>
                                                    </div>
                                                    <i className='bx bx-briefcase text-2xl text-[#7A8C5D]'></i>
                                                </div>
                                            </div>
                                            <div className="bg-white rounded-lg p-3 border border-[#E8EDE0]">
                                                <div className="flex items-center justify-between">
                                                    <div>
                                                        <p className="text-xs text-gray-500 font-medium mb-1">Similar Projects</p>
                                                        <p className="text-sm text-gray-900 font-semibold">{bid.similar_projects}</p>
                                                    </div>
                                                    <i className='bx bx-collection text-2xl text-[#8B9B6C]'></i>
                                                </div>
                                            </div>
                                        </div>

                                        {/* Scores (if evaluated) */}
                                        {bid.is_evaluated === 'YES' && (
                                            <div className="bg-white rounded-xl p-5 border-2 border-[#D4DACC] mb-5">
                                                <h4 className="text-sm font-bold text-gray-800 mb-4 flex items-center">
                                                    <i className='bx bx-bar-chart text-[#6B7C4E] mr-2'></i>
                                                    Evaluation Scores
                                                </h4>
                                                <div className="grid grid-cols-3 gap-4 mb-4">
                                                    <div className="text-center">
                                                        <div className="bg-[#F5F7F0] rounded-lg p-3 border border-[#E8EDE0]">
                                                            <p className="text-xs text-gray-500 font-semibold mb-2">Financial</p>
                                                            <div className={`text-3xl font-extrabold ${getScoreColor(bid.financial_score)}`}>
                                                                {bid.financial_score}
                                                            </div>
                                                            <p className="text-xs text-gray-400 mt-1">/ 100</p>
                                                        </div>
                                                    </div>
                                                    <div className="text-center">
                                                        <div className="bg-[#F5F7F0] rounded-lg p-3 border border-[#E8EDE0]">
                                                            <p className="text-xs text-gray-500 font-semibold mb-2">Technical</p>
                                                            <div className={`text-3xl font-extrabold ${getScoreColor(bid.technical_score)}`}>
                                                                {bid.technical_score}
                                                            </div>
                                                            <p className="text-xs text-gray-400 mt-1">/ 100</p>
                                                        </div>
                                                    </div>
                                                    <div className="text-center">
                                                        <div className="bg-[#6B7C4E] rounded-lg p-3 text-white">
                                                            <p className="text-xs text-white font-semibold mb-2">Overall</p>
                                                            <div className="text-3xl font-extrabold text-white">
                                                                {bid.overall_score}
                                                            </div>
                                                            <p className="text-xs text-white/70 mt-1">/ 100</p>
                                                        </div>
                                                    </div>
                                                </div>

                                                {bid.recommendation && (
                                                    <div className="bg-[#F5F7F0] rounded-lg p-4 border border-[#D4DACC]">
                                                        <div className="flex items-start space-x-2">
                                                            <div className="bg-[#E8EDE0] rounded-full p-1.5 flex-shrink-0">
                                                                <i className='bx bx-bulb text-[#6B7C4E]'></i>
                                                            </div>
                                                            <div>
                                                                <p className="text-xs font-bold text-gray-700 mb-1">AI Recommendation</p>
                                                                <p className="text-sm text-gray-600 leading-relaxed">{bid.recommendation}</p>
                                                            </div>
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        )}

                                        {/* Technical Proposal */}
                                        {bid.technical_proposal && (
                                            <div className="bg-white rounded-xl p-5 border-2 border-[#D4DACC] mb-5">
                                                <h4 className="text-sm font-bold text-gray-800 mb-3 flex items-center">
                                                    <i className='bx bx-file-blank text-[#6B7C4E] mr-2'></i>
                                                    Technical Proposal
                                                </h4>
                                                <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-wrap">
                                                    {bid.technical_proposal}
                                                </p>
                                            </div>
                                        )}

                                        {/* Actions & Contact */}
                                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                            {/* View as PDF Button */}
                                            <button
                                                onClick={() => handleViewPdf(bid)}
                                                className="flex items-center space-x-3 bg-white p-4 rounded-xl border-2 border-[#D4DACC] hover:border-[#6B7C4E] transition-colors"
                                            >
                                                <div className="bg-[#E8EDE0] rounded-lg p-2.5">
                                                    <i className='bx bxs-file-pdf text-2xl text-[#6B7C4E]'></i>
                                                </div>
                                                <div className="text-left">
                                                    <h4 className="font-bold text-gray-900 text-sm">View as PDF</h4>
                                                    <p className="text-xs text-gray-600">Technical Proposal Document</p>
                                                </div>
                                            </button>
                                            
                                            {/* Email Bidder Button */}
                                            {bid.bidder_email && (
                                                <button
                                                    onClick={() => handleEmailBidder(bid)}
                                                    className="flex items-center space-x-3 bg-white p-4 rounded-xl border-2 border-[#D4DACC] hover:border-[#7A8C5D] transition-colors"
                                                >
                                                    <div className="bg-[#E8EDE0] rounded-lg p-2.5">
                                                        <i className='bx bx-envelope text-2xl text-[#7A8C5D]'></i>
                                                    </div>
                                                    <div className="text-left">
                                                        <h4 className="font-bold text-gray-900 text-sm">Email Bidder</h4>
                                                        <p className="text-xs text-gray-600">Compose in Gmail</p>
                                                    </div>
                                                </button>
                                            )}
                                        </div>

                                        {/* Contact Info */}
                                        <div className="flex flex-wrap items-center gap-4 mt-4 pt-4 border-t-2 border-[#E8EDE0]">
                                            {bid.bidder_email && (
                                                <div className="flex items-center space-x-2 text-sm">
                                                    <div className="bg-white rounded-full p-1.5 border border-[#E8EDE0]">
                                                        <i className='bx bx-envelope text-[#6B7C4E]'></i>
                                                    </div>
                                                    <span className="text-gray-600">{bid.bidder_email}</span>
                                                </div>
                                            )}
                                            {bid.bidder_phone && (
                                                <div className="flex items-center space-x-2 text-sm">
                                                    <div className="bg-white rounded-full p-1.5 border border-[#E8EDE0]">
                                                        <i className='bx bx-phone text-[#7A8C5D]'></i>
                                                    </div>
                                                    <span className="text-gray-600">{bid.bidder_phone}</span>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* PDF Preview Modal */}
            {showPdfModal && selectedBidForPdf && (
                <div 
                    className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4"
                    onClick={handleClosePdfModal}
                >
                    <div 
                        className="bg-white rounded-2xl shadow w-full max-w-4xl max-h-[90vh] flex flex-col border-4 border-[#8B9B6C]"
                        onClick={(e) => e.stopPropagation()}
                    >
                        {/* Modal Header */}
                        <div className="flex items-center justify-between p-6 bg-[#F5F7F0] border-b-2 border-[#D4DACC] rounded-t-2xl">
                            <div className="flex items-center space-x-4">
                                <div className="bg-gradient-to-br from-[#E8EDE0] to-[#D4DACC] rounded-xl p-3">
                                    <i className='bx bxs-file-pdf text-4xl text-[#6B7C4E]'></i>
                                </div>
                                <div>
                                    <h3 className="text-2xl font-extrabold text-gray-900">Technical Proposal PDF</h3>
                                    <p className="text-sm text-gray-600 font-medium">{selectedBidForPdf.bidder_company}</p>
                                </div>
                            </div>
                            <button
                                onClick={handleClosePdfModal}
                                className="text-gray-400 hover:text-[#6B7C4E] transition-colors hover:bg-[#F5F7F0] rounded-full p-2"
                            >
                                <i className='bx bx-x text-4xl'></i>
                            </button>
                        </div>

                        {/* PDF Content */}
                        <div className="flex-1 overflow-auto p-6 bg-gray-50">
                            <iframe
                                srcDoc={generatePdfContent(selectedBidForPdf)}
                                className="w-full h-full min-h-[600px] bg-white rounded-lg shadow-sm border border-gray-200"
                                title="Technical Proposal PDF Preview"
                            />
                        </div>

                        {/* Modal Footer */}
                        <div className="flex items-center justify-between p-6 border-t border-gray-200 bg-gray-50">
                            <button
                                onClick={() => {
                                    const printWindow = window.open('', '', 'height=800,width=800');
                                    printWindow.document.write(generatePdfContent(selectedBidForPdf));
                                    printWindow.document.close();
                                    printWindow.print();
                                }}
                                className="px-6 py-2 bg-[#6B7C4E] text-white rounded-lg hover:bg-[#556338] transition-colors flex items-center space-x-2"
                            >
                                <i className='bx bx-printer text-xl'></i>
                                <span>Print PDF</span>
                            </button>
                            <button
                                onClick={handleClosePdfModal}
                                className="px-6 py-2 bg-gray-300 text-gray-700 rounded-lg hover:bg-gray-400 transition-colors"
                            >
                                Close
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
