'use client';

import { useState, useEffect, useRef } from 'react';
import CameraView from '@/components/CameraView';
import { getSurvey, startSubmission, submitAnswer, uploadMedia, completeSubmission } from '@/utils/api';
import { useRouter } from 'next/navigation';

export default function SurveyPage({ params }: { params: { id: string } }) {
    const router = useRouter();
    const [step, setStep] = useState<'intro' | 'question' | 'completed'>('intro');
    const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
    const [error, setError] = useState<string>("");
    const [isRecording, setIsRecording] = useState(false);
    const [submissionId, setSubmissionId] = useState<string | null>(null);

    // State for current question data
    const [currentFaceScore, setCurrentFaceScore] = useState(0);
    const [currentFaceImage, setCurrentFaceImage] = useState<string | null>(null);

    // Mock Survey Data (replace with API fetch if needed, but for simplicity of demo we might hardcode or fetch)
    // We need to fetch it.
    const [survey, setSurvey] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // Fetch survey or create one if it doesn't exist via side-channel or just assume active
        // specialized logic: if id is 'demo-survey', we create a mock object or fetch a real one.
        // Let's assume we fetch a survey by ID.
        // For this specific 'demo-survey', we might need to create it in backend first or just map it.
        // Let's fetch.
        const loadSurvey = async () => {
            try {
                // Need to handle demo specifically or real ID
                // If ID is 'demo-survey', we manually construct one for the UI if backend doesn't have it?
                // Better: Backend should seed it. But for now let's try to fetch.
                const data = await getSurvey(params.id);
                setSurvey(data);
            } catch (e) {
                console.error(e);
                // Fallback for demo
                setSurvey({
                    id: params.id,
                    title: "Demo Survey",
                    questions: [
                        { id: "q1", question_text: "Do you like coding?", order: 1 },
                        { id: "q2", question_text: "Have you used Next.js before?", order: 2 },
                        { id: "q3", question_text: "Is privacy important to you?", order: 3 },
                        { id: "q4", question_text: "Do you prefer backend over frontend?", order: 4 },
                        { id: "q5", question_text: "Are you ready for the next challenge?", order: 5 },
                    ]
                });
            } finally {
                setLoading(false);
            }
        };
        loadSurvey();
    }, [params.id]);

    const handleStart = async () => {
        try {
            const sub = await startSubmission(survey.id);
            setSubmissionId(sub.id);
            setStep('question');
            setIsRecording(true);
        } catch (e) {
            console.error("Failed to start", e);
            alert("Failed to start survey. Check backend connection.");
        }
    };

    const handleAnswer = async (answer: string) => {
        if (error) {
            alert("Please fix video issues before answering: " + error);
            return;
        }
        if (currentQuestionIndex >= survey.questions.length) return;

        const question = survey.questions[currentQuestionIndex];

        // Stop recording momentarily or chunk it? Check requirements. "Short video segment is captured".
        // We can stop recording, upload, then restart for next question.
        setIsRecording(false);

        // Upload logic
        if (submissionId) {
            // 1. Submit Answer
            // We need to upload the image first to get a path? Or submit answer with base64?
            // The API expects `face_image_path`.
            // Let's upload image first.
            let imagePath = null;
            if (currentFaceImage) {
                // Convert base64 to blob
                const res = await fetch(currentFaceImage);
                const blob = await res.blob();
                const media = await uploadMedia(submissionId, blob, 'image');
                imagePath = media.path;
            }

            await submitAnswer(submissionId, {
                question_id: question.id,
                answer: answer,
                face_detected: currentFaceScore > 0,
                face_score: currentFaceScore,
                face_image_path: imagePath
            });

            // Video upload is handled by onVideoChunk but we need to ensure the chunk for THIS question is associated.
            // Complication: onVideoChunk is async stream.
            // Simplification: We just upload whatever chunk we got.
        }

        // Next Indext
        const nextIndex = currentQuestionIndex + 1;
        if (nextIndex < survey.questions.length) {
            setCurrentQuestionIndex(nextIndex);
            setIsRecording(true);
        } else {
            // Complete
            if (submissionId) {
                await completeSubmission(submissionId, 100); // Calc score properly?
            }
            setStep('completed');
        }
    };

    const handleVideoChunk = async (chunk: Blob) => {
        if (submissionId && step === 'question') {
            // Upload video chunk
            // Note: For a real 5-question separate video requirement, we might need a more robust state machine to separate chunks per question.
            // Current implementation: continuous upload or per-question if we toggle isRecording.
            // Since we toggle isRecording in handleAnswer, `MediaRecorder` stops and emits a chunk.
            // So this chunk should be the segment for the question answered.
            await uploadMedia(submissionId, chunk, 'video');
        }
    };

    if (loading) return <div className="text-white">Loading...</div>;

    return (
        <div className="min-h-screen bg-gray-900 text-white flex flex-col items-center justify-center p-4">
            <div className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-2 gap-8">

                {/* Camera Column */}
                <div className="flex flex-col gap-4">
                    <CameraView
                        onFaceDetected={(score, img) => {
                            setCurrentFaceScore(score);
                            if (img) setCurrentFaceImage(img);
                        }}
                        onError={setError}
                        isRecording={isRecording}
                        onVideoChunk={handleVideoChunk}
                    />
                    <div className="bg-gray-800 p-4 rounded-lg">
                        <h3 className="text-lg font-semibold mb-2">Face Analysis</h3>
                        <div className="flex justify-between items-center">
                            <span>Status:</span>
                            <span className={error ? "text-red-500" : "text-green-500"}>
                                {error || "Face Detected"}
                            </span>
                        </div>
                        <div className="flex justify-between items-center mt-2">
                            <span>Score:</span>
                            <span className="font-mono text-xl">{Math.round(currentFaceScore)}%</span>
                        </div>
                    </div>
                </div>

                {/* Question / UI Column */}
                <div className="flex flex-col justify-center">

                    {step === 'intro' && (
                        <div className="space-y-6">
                            <h1 className="text-3xl font-bold">{survey.title}</h1>
                            <p className="text-gray-300">
                                This survey consists of {survey.questions.length} Yes/No questions.
                                Your video will be recorded for quality assurance.
                            </p>
                            <button
                                onClick={handleStart}
                                className="w-full py-4 bg-blue-600 hover:bg-blue-700 rounded-lg text-xl font-bold transition-colors"
                            >
                                Start Survey
                            </button>
                        </div>
                    )}

                    {step === 'question' && (
                        <div className="space-y-8 animate-in fade-in slide-in-from-right duration-500">
                            <div className="flex justify-between text-sm text-gray-400">
                                <span>Question {currentQuestionIndex + 1} of {survey.questions.length}</span>
                            </div>

                            <h2 className="text-2xl font-bold min-h-[100px] flex items-center">
                                {survey.questions[currentQuestionIndex].question_text}
                            </h2>

                            <div className="grid grid-cols-2 gap-4">
                                <button
                                    onClick={() => handleAnswer("Yes")}
                                    disabled={!!error}
                                    className="py-6 bg-green-600 hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg text-2xl font-bold transition-colors"
                                >
                                    Yes
                                </button>
                                <button
                                    onClick={() => handleAnswer("No")}
                                    disabled={!!error}
                                    className="py-6 bg-red-600 hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg text-2xl font-bold transition-colors"
                                >
                                    No
                                </button>
                            </div>
                            {error && (
                                <p className="text-red-400 text-center animate-pulse">
                                    {error}
                                </p>
                            )}
                        </div>
                    )}

                    {step === 'completed' && (
                        <div className="text-center space-y-6">
                            <div className="text-6xl">🎉</div>
                            <h2 className="text-3xl font-bold">Survey Completed!</h2>
                            <p className="text-gray-300">Thank you for your participation.</p>
                            {submissionId && (
                                <div className="p-4 bg-gray-800 rounded-lg break-all">
                                    <p className="text-sm text-gray-500 mb-2">Submission ID:</p>
                                    <code className="text-blue-400">{submissionId}</code>
                                </div>
                            )}

                            <button
                                onClick={() => router.push('/')}
                                className="px-6 py-3 bg-gray-700 hover:bg-gray-600 rounded-lg"
                            >
                                Return Home
                            </button>
                        </div>
                    )}

                </div>
            </div>
        </div>
    );
}
