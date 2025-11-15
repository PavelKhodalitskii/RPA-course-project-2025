import { useState } from "react";

type HeaderProps = {
    onMenuToggle: (isMenuOpen: boolean) => void
    isMenuOpen: boolean
}

function Header({ onMenuToggle, isMenuOpen }: HeaderProps) {
    // const [isMenuOpen, setIsMenuOpen] = useState(true);

    const toggleMenu = () => {
        onMenuToggle(!isMenuOpen);
    };

    return (
        <>
            <header className="bg-white shadow-sm">
                <div className="container w-full px-5 py-4 flex items-center justify-between">
                    <button onClick={toggleMenu}
                        className="p-2 focus:outline-none float-right"
                    >
                        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M4 6h16M4 12h16M4 18h16"
                            />
                        </svg>
                    </button>
                </div>
            </header>

            {/* Боковое меню */}
            <div
                className={`fixed inset-y-0 left-0 w-1/4 min-w-70 bg-gray-900 text-white transform ${
                isMenuOpen ? "translate-x-0" : "-translate-x-full"
                } transition-transform duration-300 ease-in-out z-50`}
            >
                <div className="p-4">
                    <button onClick={toggleMenu} className="p-2 focus:outline-none float-right">
                        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M6 18L18 6M6 6l12 12"
                            />
                        </svg>
                    </button>
                </div>
                <nav className="flex flex-col h-full mt-10">
                    <a href="/" className="py-8 pl-5 hover:bg-red-500">
                        Отчёты
                    </a>                
                    {/* <a href="/mailing/" className="py-8 pl-5 hover:bg-red-500">
                        Рассылки
                    </a> */}
                </nav>
            </div>
        </>
    );
}

export default Header;
