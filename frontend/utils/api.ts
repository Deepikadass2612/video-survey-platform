import axios from 'axios';

// In production, this should be an environment variable
const BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
    baseURL: BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const getSurvey = async (id: string) => {
    const response = await api.get(`/surveys/${id}`);
    return response.data;
};

export const startSubmission = async (surveyId: string) => {
    const response = await api.post(`/surveys/${surveyId}/start`);
    return response.data;
};

export const submitAnswer = async (submissionId: string, data: any) => {
    const response = await api.post(`/submissions/${submissionId}/answers`, data);
    return response.data;
};

export const uploadMedia = async (submissionId: string, file: Blob, type: 'video' | 'image') => {
    const formData = new FormData();
    formData.append('file', file, `media.${type === 'video' ? 'webm' : 'png'}`);
    formData.append('type', type);

    const response = await api.post(`/submissions/${submissionId}/media`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

export const completeSubmission = async (submissionId: string, overallScore: number) => {
    const response = await api.post(`/submissions/${submissionId}/complete`, { overall_score: overallScore });
    return response.data;
};

export default api;
