import { useState } from 'react';

import Header from '@/components/Header';
import ReportCard from "@/components/Report"


type ReportConfig = {
    title: string;
    endpoint: string;
}

function ReportsPage() {
    const [isMenuOpen, setIsMenuOpen] = useState(true);

    const reports: ReportConfig[] = [
        {
            title: "Финансовый отчет",
            endpoint: "/api/reports/finance_report"
        },
        {
            title: "Комплексный отчет", 
            endpoint: "/api/reports/complex_report"
        }
    ];

    return (
        <div className="min-h-screen flex flex-col">
            <Header onMenuToggle={setIsMenuOpen} isMenuOpen={isMenuOpen} />
            <div className={`mt-5 p-5 flex flex-col gap-5 self-center ${isMenuOpen ? "w-3/4" : "w-5/6"}`} 
                 style={isMenuOpen ? { marginLeft: '25%', minWidth: "17.5rem" } : {}}>           
                {reports.map((report, index) => (
                    <ReportCard 
                        key={index}
                        title={report.title}
                        endpoint={report.endpoint}
                    />
                ))}
            </div>
        </div>
    );
}

export default ReportsPage
