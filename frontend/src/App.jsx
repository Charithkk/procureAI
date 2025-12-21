import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import TenderList from './pages/TenderList';
import TenderDetail from './pages/TenderDetail';
import TendersList from './pages/TendersList';
import BidsList from './pages/BidsList';

function App() {
    return (
        <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
            <Layout>
                <Routes>
                    <Route path="/" element={<Dashboard />} />
                    <Route path="/tenders" element={<TenderList />} />
                    <Route path="/tenders/:tenderId" element={<TenderDetail />} />
                    <Route path="/evaluated-tenders" element={<TendersList />} />
                    <Route path="/bids/:tenderId" element={<BidsList />} />
                </Routes>
            </Layout>
        </Router>
    );
}

export default App;
