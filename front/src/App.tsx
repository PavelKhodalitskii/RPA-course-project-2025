import { useState } from 'react'

import { BrowserRouter, Routes, Route } from 'react-router-dom';

import './App.css'
import ReportsPage from '@/pages/reports';


function Router() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<ReportsPage />} />
                {/* <Route path="/mailing/" element={<IULSPage />} /> */}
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
