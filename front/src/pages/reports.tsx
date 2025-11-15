import { useState } from 'react';

import Header from '@/components/Header';
import ReportCard from "@/components/Report"

const reportConfigs = {
    finance: {
        title: "Финансовый отчет",
        endpoint: "/reports/finance_report"
    },
    complex: {
        title: "Комплексный отчет",
        endpoint: "/reports/complex_report"
    }
}

function ReportsPage() {
    const [isMenuOpen, setIsMenuOpen] = useState(true);

    return (
        <div className="min-h-screen flex flex-col">
            <Header onMenuToggle={setIsMenuOpen} isMenuOpen={isMenuOpen} />
            <div className={`mt-5 p-5 flex flex-col gap-5 self-center ${isMenuOpen ? "w-3/4" : "w-5/6"}`} 
                 style={isMenuOpen ? { marginLeft: '25%', minWidth: "17.5rem" } : {}}>           
                <ReportCard 
                    {...reportConfigs.finance}
                />
                <ReportCard 
                    {...reportConfigs.complex}
                />
            </div>
        </div>
    );
}

export default ReportsPage
