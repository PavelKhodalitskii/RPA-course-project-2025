import { useState } from "react";
import { useForm } from 'react-hook-form'

import apiClient from "@/api/client";
import { RingLoader } from "react-spinners";


type FormData = {
    dummy: string;
};

type ReportCardProps = {
    title: string
    endpoint: string
}

function ReportCard(props: ReportCardProps) {
    const {
        register,
        handleSubmit,
    } = useForm<FormData>();

    const [loading, setLoading] = useState<boolean>(false);
    const [submittingError, setSubmittingError] = useState<string | null>();
    const [reportHtml, setReportHtml] = useState<string | null>(null);

    const onSubmit = async (data: FormData) => {
        setSubmittingError(null);
        setLoading(true);
        setReportHtml(null);

        try {
            const response = await apiClient.post(props.endpoint, JSON.stringify(data),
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