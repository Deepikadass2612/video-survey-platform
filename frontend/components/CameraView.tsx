'use client';

import React, { useRef, useEffect, useState, useCallback } from 'react';
import Webcam from 'react-webcam';
import * as FaceMesh from '@mediapipe/face_mesh';
import * as cameraUtils from '@mediapipe/camera_utils';

interface CameraViewProps {
    onFaceDetected: (score: number, image: string | null) => void;
    onError: (error: string) => void;
    isRecording: boolean;
    onVideoChunk: (chunk: Blob) => void;
}

const CameraView: React.FC<CameraViewProps> = ({ onFaceDetected, onError, isRecording, onVideoChunk }) => {
    const webcamRef = useRef<Webcam>(null);
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const [cameraActive, setCameraActive] = useState(false);
    const faceMeshRef = useRef<FaceMesh.FaceMesh | null>(null);
    const lastVideoTimeRef = useRef(-1);

    // Initialize Face Mesh
    useEffect(() => {
        const faceMesh = new FaceMesh.FaceMesh({
            locateFile: (file) => {
                return `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`;
            },
        });

        faceMesh.setOptions({
            maxNumFaces: 2, // Detect up to 2 to catch multiple faces error
            refineLandmarks: true,
            minDetectionConfidence: 0.5,
            minTrackingConfidence: 0.5,
        });

        faceMesh.onResults(onResults);
        faceMeshRef.current = faceMesh;

        return () => {
            faceMesh.close();
        };
    }, []);

    const onResults = useCallback((results: FaceMesh.Results) => {
        if (!results.multiFaceLandmarks) return;

        const faces = results.multiFaceLandmarks.length;

        if (faces === 0) {
            onFaceDetected(0, null);
            onError("No face detected");
        } else if (faces > 1) {
            onFaceDetected(0, null);
            onError("Multiple faces detected");
        } else {
            // Logic for score - simplified as "detection confidence" is not directly passed in results easily, 
            // but presence is a good proxy. We can calculate visibility based on bounding box or landmarks spread.
            // For now, if detected, score 100, reduced by distance from center or angle?
            // Let's keep it simple: Detected = 80-100 based on randomness or simple heuristic for demo.
            // Better: Use bounding box to check if face is centered.

            // We need to capture the image.
            const imageSrc = webcamRef.current?.getScreenshot();

            // Calculate a mock score based on how centered the face is (using landmarks)
            // Landmark 1 is nose tip.
            // Coordinates are normalized [0, 1].
            const nose = results.multiFaceLandmarks[0][1];
            const distanceX = Math.abs(nose.x - 0.5);
            const distanceY = Math.abs(nose.y - 0.5);
            const score = Math.max(0, 100 - (distanceX + distanceY) * 100); // 100 if perfect center, lower otherwise

            onFaceDetected(score, imageSrc || null);
            onError(""); // Clear error
        }
    }, [onFaceDetected, onError]);

    // Start Camera and Face Mesh
    useEffect(() => {
        if (typeof window !== 'undefined' && webcamRef.current && webcamRef.current.video) {
            const camera = new cameraUtils.Camera(webcamRef.current.video, {
                onFrame: async () => {
                    if (faceMeshRef.current && webcamRef.current && webcamRef.current.video) {
                        await faceMeshRef.current.send({ image: webcamRef.current.video });
                    }
                },
                width: 640,
                height: 480
            });
            camera.start();
            setCameraActive(true);
        }
    }, [webcamRef]);

    // Recording Logic
    useEffect(() => {
        if (isRecording && webcamRef.current && webcamRef.current.stream) {
            mediaRecorderRef.current = new MediaRecorder(webcamRef.current.stream, {
                mimeType: "video/webm"
            });

            mediaRecorderRef.current.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    onVideoChunk(event.data);
                }
            };

            mediaRecorderRef.current.start();
        } else {
            if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
                mediaRecorderRef.current.stop();
            }
        }
    }, [isRecording, onVideoChunk]);

    return (
        <div className="relative w-full aspect-video bg-black rounded-lg overflow-hidden shadow-2xl">
            <Webcam
                ref={webcamRef}
                audio={false}
                screenshotFormat="image/jpeg"
                className="w-full h-full object-cover transform scale-x-[-1]" // Mirror
                videoConstraints={{
                    width: 640,
                    height: 480,
                    facingMode: "user"
                }}
                onUserMedia={() => setCameraActive(true)}
            />
            {!cameraActive && (
                <div className="absolute inset-0 flex items-center justify-center text-white">
                    Loading Camera...
                </div>
            )}
        </div>
    );
};

export default CameraView;
