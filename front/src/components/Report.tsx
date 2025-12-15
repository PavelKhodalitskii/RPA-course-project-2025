import { useState, useEffect } from "react";
import { useForm } from 'react-hook-form'

import apiClient from "@/api/client";
import { RingLoader } from "react-spinners";


type FormData = {
    dummy: string;
    create_mailing: boolean;
    mail_to: string[];
};

type ReportCardProps = {
    title: string
    endpoint: string
}

type Email = {
    id: number;
    email: string;
}

function ReportCard(props: ReportCardProps) {
    const {
        register,
        handleSubmit,
        watch,
    } = useForm<FormData>({
        defaultValues: {
            create_mailing: false,
            mail_to: []
        }
    });

    const [loading, setLoading] = useState<boolean>(false);
    const [submittingError, setSubmittingError] = useState<string | null>();
    const [reportHtml, setReportHtml] = useState<string | null>(null);
    
    // Состояния для управления почтами
    const [availableEmails, setAvailableEmails] = useState<Email[]>([]);
    const [loadingEmails, setLoadingEmails] = useState<boolean>(false);
    const [newEmail, setNewEmail] = useState<string>('');
    const [customEmails, setCustomEmails] = useState<string[]>([]);

    // Отслеживаем состояние галочки "Создать рассылку"
    const createMailing = watch('create_mailing');

    useEffect(() => {
        fetchAvailableEmails();
    }, []);

    const fetchAvailableEmails = async () => {
        setLoadingEmails(true);
        try {
            const response = await apiClient.get('/api/mailing/mails');

            let emails: Email[] = [];


            response.data.forEach((email: string, index: number) => {
                let email_obj: Email = {id: index, email: email};
                emails.push(email_obj);
            })

            setAvailableEmails(emails);
        } catch (error) {
            console.error('Ошибка при загрузке почт:', error);
            setSubmittingError('Не удалось загрузить список почт');
        } finally {
            setLoadingEmails(false);
        }
    };

    const addCustomEmail = () => {
        if (newEmail && validateEmail(newEmail) && !customEmails.includes(newEmail)) {
            setCustomEmails(prev => [...prev, newEmail]);
            setNewEmail('');
        }
    };

    const removeCustomEmail = (email: string) => {
        setCustomEmails(prev => prev.filter(e => e !== email));
    };

    const validateEmail = (email: string) => {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    };

    const onSubmit = async (data: FormData) => {
        setSubmittingError(null);
        setLoading(true);
        setReportHtml(null);

        try {
            const submitData = {
                ...data,            
                mail_to: [...data.mail_to, ...customEmails]
            };

            const response = await apiClient.post(props.endpoint, JSON.stringify(submitData),
                {
                    headers: { "Content-Type": "application/json" },
                });

            setReportHtml(response.data);
        } catch (error) {
            console.error(error)
            setSubmittingError(String(error));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-full mx-auto p-6">
            <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col items-start align-center gap-5">
                <h2>{props.title}</h2>

                <div className="flex items-center gap-2">
                    <input 
                        type="checkbox" 
                        id="create_mailing"
                        {...register("create_mailing")}
                    />
                    <label htmlFor="create_mailing">Создать рассылку</label>
                </div>
    
                {createMailing && (
                    <div className="w-full p-4 border border-gray-300 rounded-lg">
                        <h3 className="text-lg font-semibold mb-4">Выберите почты для рассылки:</h3>
                        
                        {/* Список доступных почт */}
                        {loadingEmails ? (
                            <div>Загрузка списка почт...</div>
                        ) : (
                            <div className="mb-6">
                                <h4 className="font-medium mb-2">Доступные почты:</h4>
                                <div className="flex flex-col gap-2 max-h-40 overflow-y-auto">
                                    {availableEmails.map((emailObj) => (
                                        <div key={emailObj.id} className="flex flex items-center gap-2">
                                            <input 
                                                type="checkbox" 
                                                value={emailObj.email}
                                                {...register("mail_to")}
                                                id={`email-${emailObj.id}`}
                                            />
                                            <label htmlFor={`email-${emailObj.id}`}>
                                                {emailObj.email}
                                            </label>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Добавление кастомной почты */}
                        <div className="mb-4">
                            <h4 className="font-medium mb-2">Добавить почту:</h4>
                            <div className="flex gap-2">
                                <input
                                    type="text"
                                    value={newEmail}
                                    onChange={(e) => setNewEmail(e.target.value)}
                                    placeholder="Введите email"
                                    className="flex-1 p-2 border border-gray-300 rounded-md"
                                    onKeyPress={(e) => {
                                        if (e.key === 'Enter') {
                                            e.preventDefault();
                                            addCustomEmail();
                                        }
                                    }}
                                />
                                <button
                                    type="button"
                                    onClick={addCustomEmail}
                                    disabled={!newEmail || !validateEmail(newEmail)}
                                    className="bg-blue-500 text-white p-2 rounded-md hover:bg-blue-700 disabled:bg-blue-300 disabled:text-gray-600"
                                >
                                    Добавить
                                </button>
                            </div>
                            {newEmail && !validateEmail(newEmail) && (
                                <p className="text-red-500 text-sm mt-1">Введите корректный email</p>
                            )}
                        </div>

                        {/* Список добавленных кастомных почт */}
                        {customEmails.length > 0 && (
                            <div>
                                <h4 className="font-medium mb-2">Добавленные почты:</h4>
                                <div className="flex flex-wrap gap-2">
                                    {customEmails.map((email, index) => (
                                        <div 
                                            key={index}
                                            className="flex items-center gap-2 bg-gray-100 px-3 py-1 rounded-full"
                                        >
                                            <span>{email}</span>
                                            <button
                                                type="button"
                                                onClick={() => removeCustomEmail(email)}
                                                className="text-red-500 hover:text-red-700"
                                            >
                                                
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                )}

                {loading ? (
                    <RingLoader
                        color="#ff2d00"
                        loading={loading}
                        size={50}
                        aria-label="Loading Spinner"
                    />) : (submittingError ? (
                            <div className="text-red-500">{submittingError}</div>
                        ) : (<></>))
                }

                <input type="hidden" value={"123"} {...register("dummy")}/>

                <input type="submit" disabled={loading} value={loading ? "Ожидаем..." : "Сформировать"}
                    className='bg-red-500 p-2 rounded-md hover:bg-red-700 disabled:bg-red-300 disabled:text-gray-600'
                />
            </form>

            {reportHtml && (
                <div className="mt-8">
                    <h3 className="text-lg font-semibold mb-4">Preview отчета:</h3>
                    <iframe
                        srcDoc={reportHtml}
                        className="w-full h-96 border border-gray-300 rounded-lg"
                        title="Report Preview"
                    />
                </div>
            )}
        </div>
    )
}

export default ReportCard;