import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import TenderList from './pages/TenderList';
import TenderDetail from './pages/TenderDetail';

function App() {
    return (
        <Router>
            <Layout>
                <Routes>
                    <Route path="/" element={<Dashboard />} />
                    <Route path="/tenders" element={<TenderList />} />
                    <Route path="/tenders/:tenderId" element={<TenderDetail />} />
                </Routes>
            </Layout>
        </Router>
    );
}

export default App;
