import { useState, useEffect } from "react";
import { useForm } from 'react-hook-form';

import apiClient from "@/api/client";
import { RingLoader } from "react-spinners";

type ReportType = 'finance' | 'complex';
type ReportTimeType = 'month' | 'week' | 'year';
type MailDateType = 'every_month' | 'every_week' | 'specific_date';

type FormData = {
    mail_to: string[];
    report_time_type: ReportTimeType;
    report_type: ReportType;
    mail_date_type: MailDateType;
    mail_date_value: string;
    is_active: boolean;
};

type Rule = {
    id: string;
    mail_to: string[];
    report_time_type: ReportTimeType;
    report_type: ReportType;
    mail_date: {
        type: MailDateType;
        value: string;
    };
    is_active: boolean;
    created_at: string;
    updated_at: string;
};

type Email = {
    id: number;
    email: string;
};

function ReportRules() {
    const {
        register,
        handleSubmit,
        watch,
        setValue,
        reset,
        formState: { errors },
    } = useForm<FormData>({
        defaultValues: {
            mail_to: [],
            report_time_type: 'month',
            report_type: 'finance',
            mail_date_type: 'every_month',
            mail_date_value: '',
            is_active: true,
        }
    });

    const [loading, setLoading] = useState<boolean>(false);
    const [submittingError, setSubmittingError] = useState<string | null>();
    const [rules, setRules] = useState<Rule[]>([]);
    const [loadingRules, setLoadingRules] = useState<boolean>(true);
    const [editingRuleId, setEditingRuleId] = useState<string | null>(null);
    
    // Состояния для управления почтами
    const [availableEmails, setAvailableEmails] = useState<Email[]>([]);
    const [loadingEmails, setLoadingEmails] = useState<boolean>(false);
    const [newEmail, setNewEmail] = useState<string>('');
    const [customEmails, setCustomEmails] = useState<string[]>([]);

    // Отслеживаем тип даты для отображения соответствующего поля ввода
    const mailDateType = watch('mail_date_type');

    useEffect(() => {
        fetchAvailableEmails();
        fetchRules();
    }, []);

    const fetchAvailableEmails = async () => {
        setLoadingEmails(true);
        try {
            const response = await apiClient.get('/api/mailing/mails');
            let emails: Email[] = [];

            response.data.forEach((email: string, index: number) => {
                let email_obj: Email = {id: index, email: email};
                emails.push(email_obj);
            });

            setAvailableEmails(emails);
        } catch (error) {
            console.error('Ошибка при загрузке почт:', error);
            setSubmittingError('Не удалось загрузить список почт');
        } finally {
            setLoadingEmails(false);
        }
    };

    const fetchRules = async () => {
        setLoadingRules(true);
        try {
            const response = await apiClient.get('/api/mailing/');
            setRules(response.data);
        } catch (error) {
            console.error('Ошибка при загрузке правил:', error);
            setSubmittingError('Не удалось загрузить список правил');
        } finally {
            setLoadingRules(false);
        }
    };

    const addCustomEmail = () => {
        if (newEmail && validateEmail(newEmail) && !customEmails.includes(newEmail)) {
            setCustomEmails(prev => [...prev, newEmail]);
            setValue('mail_to', [...watch('mail_to'), newEmail]);
            setNewEmail('');
        }
    };

    const removeCustomEmail = (email: string) => {
        setCustomEmails(prev => prev.filter(e => e !== email));
        const currentMailTo = watch('mail_to');
        setValue('mail_to', currentMailTo.filter(e => e !== email));
    };

    const validateEmail = (email: string) => {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    };

    const onSubmit = async (data: FormData) => {
        setSubmittingError(null);
        setLoading(true);

        try {
            const submitData = {
                mail_to: [...data.mail_to, ...customEmails],
                report_time_type: data.report_time_type,
                report_type: data.report_type,
                mail_date: {
                    type: data.mail_date_type,
                    value: data.mail_date_value,
                },
                is_active: data.is_active,
            };

            if (editingRuleId) {
                // Обновление существующего правила
                await apiClient.put(`/api/mailing/${editingRuleId}`, JSON.stringify(submitData), {
                    headers: { "Content-Type": "application/json" },
                });
            } else {
                // Создание нового правила
                await apiClient.post('/api/mailing/', JSON.stringify(submitData), {
                    headers: { "Content-Type": "application/json" },
                });
            }

            // Сброс формы и обновление списка
            reset();
            setCustomEmails([]);
            fetchRules();
            setEditingRuleId(null);
        } catch (error) {
            console.error(error);
            setSubmittingError(String(error));
        } finally {
            setLoading(false);
        }
    };

    const handleEdit = (rule: Rule) => {
        setEditingRuleId(rule.id);
        
        // Устанавливаем значения формы
        setValue('mail_to', rule.mail_to.filter(email => 
            availableEmails.some(available => available.email === email)
        ));
        
        // Разделяем email-адреса на доступные и кастомные
        const availableMails = rule.mail_to.filter(email => 
            availableEmails.some(available => available.email === email)
        );
        const customMails = rule.mail_to.filter(email => 
            !availableEmails.some(available => available.email === email)
        );
        
        setCustomEmails(customMails);
        setValue('report_time_type', rule.report_time_type);
        setValue('report_type', rule.report_type);
        setValue('mail_date_type', rule.mail_date.type);
        setValue('mail_date_value', rule.mail_date.value);
        setValue('is_active', rule.is_active);
    };

    const handleDelete = async (ruleId: string) => {
        if (!window.confirm('Вы уверены, что хотите удалить это правило?')) return;
        
        try {
            await apiClient.delete(`/api/mailing/${ruleId}`);
            fetchRules();
            if (editingRuleId === ruleId) {
                reset();
                setCustomEmails([]);
                setEditingRuleId(null);
            }
        } catch (error) {
            console.error('Ошибка при удалении правила:', error);
            setSubmittingError(String(error));
        }
    };

    const handleCancelEdit = () => {
        reset();
        setCustomEmails([]);
        setEditingRuleId(null);
    };

    // Функция для получения описания даты отправки
    const getMailDateDescription = (mailDate: Rule['mail_date']) => {
        switch (mailDate.type) {
            case 'every_month':
                return `Каждый месяц ${mailDate.value} числа`;
            case 'every_week':
                return `Каждую ${mailDate.value}`;
            case 'specific_date':
                return `Конкретная дата: ${mailDate.value}`;
            default:
                return '';
        }
    };

    return (
        <div className="w-full mx-auto p-6">
            <h2 className="text-2xl font-bold mb-6">Управление правилами рассылки</h2>
            
            <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col items-start align-center gap-5 mb-8 p-6 border border-gray-300 rounded-lg">
                <h3 className="text-lg font-semibold">{editingRuleId ? 'Редактировать правило' : 'Создать новое правило'}</h3>

                {/* Тип отчета */}
                <div className="w-full">
                    <label className="block text-sm font-medium mb-2">Тип отчета</label>
                    <select
                        {...register("report_type")}
                        className="w-full p-2 border border-gray-300 rounded-md"
                    >
                        <option value="finance">Финансовый</option>
                        <option value="complex">Комплексный</option>
                    </select>
                </div>

                {/* Тип периода */}
                <div className="w-full">
                    <label className="block text-sm font-medium mb-2">Периодичность</label>
                    <select
                        {...register("report_time_type")}
                        className="w-full p-2 border border-gray-300 rounded-md"
                    >
                        <option value="week">Неделя</option>
                        <option value="month">Месяц</option>
                        <option value="year">Год</option>
                    </select>
                </div>

                {/* Тип даты отправки */}
                <div className="w-full">
                    <label className="block text-sm font-medium mb-2">Тип даты отправки</label>
                    <select
                        {...register("mail_date_type")}
                        className="w-full p-2 border border-gray-300 rounded-md"
                    >
                        <option value="every_month">Каждый месяц</option>
                        <option value="every_week">Каждую неделю</option>
                        <option value="specific_date">Конкретная дата</option>
                    </select>
                </div>

                {/* Значение даты отправки */}
                <div className="w-full">
                    <label className="block text-sm font-medium mb-2">
                        {mailDateType === 'every_month' && 'День месяца (1-31)'}
                        {mailDateType === 'every_week' && 'День недели'}
                        {mailDateType === 'specific_date' && 'Конкретная дата (ГГГГ-ММ-ДД)'}
                    </label>
                    {mailDateType === 'every_month' ? (
                        <input
                            type="number"
                            min="1"
                            max="31"
                            {...register("mail_date_value", { required: "Обязательное поле" })}
                            className="w-full p-2 border border-gray-300 rounded-md"
                            placeholder="1-31"
                        />
                    ) : mailDateType === 'every_week' ? (
                        <select
                            {...register("mail_date_value", { required: "Обязательное поле" })}
                            className="w-full p-2 border border-gray-300 rounded-md"
                        >
                            <option value="monday">Понедельник</option>
                            <option value="tuesday">Вторник</option>
                            <option value="wednesday">Среда</option>
                            <option value="thursday">Четверг</option>
                            <option value="friday">Пятница</option>
                            <option value="saturday">Суббота</option>
                            <option value="sunday">Воскресенье</option>
                        </select>
                    ) : (
                        <input
                            type="date"
                            {...register("mail_date_value", { required: "Обязательное поле" })}
                            className="w-full p-2 border border-gray-300 rounded-md"
                        />
                    )}
                    {errors.mail_date_value && (
                        <p className="text-red-500 text-sm mt-1">{errors.mail_date_value.message}</p>
                    )}
                </div>

                {/* Статус активности */}
                <div className="flex items-center gap-2 w-full">
                    <input 
                        type="checkbox" 
                        id="is_active"
                        {...register("is_active")}
                    />
                    <label htmlFor="is_active">Активно</label>
                </div>

                {/* Список почт для рассылки */}
                <div className="w-full">
                    <h3 className="text-lg font-semibold mb-4">Выберите почты для рассылки:</h3>
                    
                    {/* Список доступных почт */}
                    {loadingEmails ? (
                        <div>Загрузка списка почт...</div>
                    ) : (
                        <div className="mb-6">
                            <h4 className="font-medium mb-2">Доступные почты:</h4>
                            <div className="flex flex-col gap-2 max-h-40 overflow-y-auto">
                                {availableEmails.map((emailObj) => (
                                    <div key={emailObj.id} className="flex items-center gap-2">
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
                                            ×
                                        </button>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {loading ? (
                    <RingLoader
                        color="#ff2d00"
                        loading={loading}
                        size={50}
                        aria-label="Loading Spinner"
                    />
                ) : submittingError ? (
                    <div className="text-red-500">{submittingError}</div>
                ) : null}

                <div className="flex gap-2">
                    <input 
                        type="submit" 
                        disabled={loading} 
                        value={loading ? "Обработка..." : editingRuleId ? "Обновить правило" : "Создать правило"}
                        className='bg-red-500 p-2 rounded-md hover:bg-red-700 disabled:bg-red-300 disabled:text-gray-600'
                    />
                    {editingRuleId && (
                        <button
                            type="button"
                            onClick={handleCancelEdit}
                            className="bg-gray-500 text-white p-2 rounded-md hover:bg-gray-700"
                        >
                            Отмена
                        </button>
                    )}
                </div>
            </form>

            {/* Список правил */}
            <div className="w-full">
                <h3 className="text-xl font-semibold mb-4">Существующие правила</h3>
                
                {loadingRules ? (
                    <div className="flex justify-center">
                        <RingLoader
                            color="#ff2d00"
                            loading={loadingRules}
                            size={50}
                            aria-label="Loading Spinner"
                        />
                    </div>
                ) : (
                    <div className="space-y-4">
                        {rules.length === 0 ? (
                            <p>Нет созданных правил</p>
                        ) : (
                            rules.map((rule) => (
                                <div 
                                    key={rule.id} 
                                    className={`p-4 border rounded-lg ${
                                        rule.is_active ? 'border-green-500 bg-green-50' : 'border-gray-300 bg-gray-50'
                                    }`}
                                >
                                    <div className="flex justify-between items-start">
                                        <div className="flex-1">
                                            <h4 className="font-semibold">
                                                {rule.report_type === 'finance' ? 'Финансовый' : 'Комплексный'} отчет
                                                {' '}
                                                {rule.report_time_type === 'week' ? 'еженедельно' : 
                                                 rule.report_time_type === 'month' ? 'ежемесячно' : 'ежегодно'}
                                            </h4>
                                            <p className="text-sm text-gray-600">
                                                Дата отправки: {getMailDateDescription(rule.mail_date)}
                                            </p>
                                            <p className="text-sm text-gray-600">
                                                Адреса рассылки: {rule.mail_to.join(', ')}
                                            </p>
                                            <p className="text-xs text-gray-500 mt-2">
                                                Создано: {new Date(rule.created_at).toLocaleString()}
                                                {rule.created_at !== rule.updated_at && ` | Обновлено: ${new Date(rule.updated_at).toLocaleString()}`}
                                            </p>
                                        </div>
                                        <div className="flex gap-2">
                                            <button
                                                onClick={() => handleEdit(rule)}
                                                className="bg-blue-500 text-white p-2 rounded-md hover:bg-blue-700"
                                            >
                                                Редактировать
                                            </button>
                                            <button
                                                onClick={() => handleDelete(rule.id)}
                                                className="bg-red-500 text-white p-2 rounded-md hover:bg-red-700"
                                            >
                                                Удалить
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}

export default ReportRules;