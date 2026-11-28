import { InfoIcon } from "@phosphor-icons/react";
import { useMockStatus, type MockStatus } from "../../hooks/useMockStatus";

const MESSAGES: Record<keyof MockStatus, string> = {
    gemini:
        "Demo mode: the Google Gemini integration is fully implemented, but suggestions currently come from sample data to avoid API usage costs.",
    amazon_search:
        "Demo mode: the Amazon product search integration is fully implemented, but results currently come from a sample catalog to avoid API usage costs.",
};

type MockNoticeProps = {
    service: keyof MockStatus;
    className?: string;
};

export default function MockNotice({ service, className = "" }: MockNoticeProps) {
    const status = useMockStatus();

    if (!status?.[service]) return null;

    return (
        <div
            role="note"
            data-testid={`mock-notice-${service}`}
            className={`flex items-start justify-center gap-2 w-full max-w-200 mx-auto px-4 py-2.5
                        rounded-2xl border text-[13px] leading-snug text-left ${className}`}
            style={{
                color: "var(--text-muted)",
                borderColor: "var(--chip-border-muted)",
            }}
        >
            <InfoIcon size={16} weight="bold" className="shrink-0 mt-px" />
            <span>{MESSAGES[service]}</span>
        </div>
    );
}
