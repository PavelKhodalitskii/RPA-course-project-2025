import { BrowserRouter, Routes, Route } from 'react-router-dom';

import ReportsPage from '@/pages/reports';
import RulesPage from '@/pages/report_rules';


function Router() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<ReportsPage />} />
                <Route path="/rules/" element={<RulesPage />} />
            </Routes>
        </BrowserRouter>
    );
}

function App() {
    return (
        <Router />
    )
}

export default App
