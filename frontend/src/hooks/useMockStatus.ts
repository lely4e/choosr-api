import { useEffect, useState } from "react";
import { authFetch } from "../utils/api/auth";
import { API_URL } from "../config";

export type MockStatus = {
    gemini: boolean;
    amazon_search: boolean;
};

// Shared across components so the status is fetched once per page load.
let request: Promise<MockStatus | null> | null = null;

function fetchMockStatus(): Promise<MockStatus | null> {
    if (!request) {
        request = authFetch(`${API_URL}/mock-status`)
            .then((response) => (response.ok ? response.json() : null))
            .catch(() => null)
            .then((status) => {
                if (!status) request = null; // allow a retry on the next mount
                return status;
            });
    }
    return request;
}

export function useMockStatus() {
    const [status, setStatus] = useState<MockStatus | null>(null);

    useEffect(() => {
        let active = true;
        fetchMockStatus().then((result) => {
            if (active) setStatus(result);
        });
        return () => {
            active = false;
        };
    }, []);

    return status;
}
