import { useEffect, useState } from "react";
import { useForm } from 'react-hook-form'

import apiClient from "@/api/client";
import { RingLoader } from "react-spinners";


type FormData = {};


function ReportCard(
    title: string,
    endpoint: string
) {
    const {
        register,
        handleSubmit,
    } = useForm<FormData>();

    const [loading, setLoading] = useState<boolean>();


    const onSubmit = async (data: FormData) => {
        setLoading(true);

        const response = await apiClient.post(endpoint, JSON.stringify(data),
            {
                headers: { "Content-Type": "application/json" },
            });

        console.log(response.data)
    }

    return (
        <div className="w-full mx-auto p-6">
            <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col items-start align-center gap-5">
                <h2>{title}</h2>

                {loading ? (
                    <RingLoader
                        color="#ff2d00"
                        loading={loading}
                        size={50}
                        aria-label="Loading Spinner"
                    />) : (<></>)
                }

                <input type="submit" disabled={loading} value={loading ? "Ожидаем..." : "Сформировать"}
                    className='bg-red-500 p-2 rounded-md hover:bg-red-700 disabled:bg-red-300 disabled:text-gray-600'
                />
            </form>
        </div>
    )
}

export default ReportCard;