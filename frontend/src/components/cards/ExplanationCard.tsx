// src/components/cards/ExplanationCard.tsx
// "Why this recommendation?" — design.md §22, Step 16 Voice with Zustand Audio Caching and Multi-language support.
import { useState, useRef } from 'react';
import { CheckCircle2, Info, Volume2, Square, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { synthesizeVoice } from '@/services/api';
import { useVoiceStore } from '@/store/voiceStore';
import { toast } from 'sonner';
import type { ConfidenceOut } from '@/types/api';

interface ExplanationCardProps {
  explanation: string;
  confidence: ConfidenceOut;
  freightNote: string;
}

const CONFIDENCE_CONFIG = {
  HIGH: { color: '#16803C', bg: '#EAF7EE', border: '#A7DEB9', label: 'HIGH CONFIDENCE' },
  MEDIUM: { color: '#B45309', bg: '#FFF7E6', border: '#FDD9A0', label: 'MEDIUM CONFIDENCE' },
  LOW: { color: '#C13515', bg: '#FFF1ED', border: '#F5C6B5', label: 'LOW CONFIDENCE' },
};

const INDIAN_LANGUAGES = [
  { code: 'od-IN', label: 'Odia (ଓଡ଼ିଆ)' },
  { code: 'hi-IN', label: 'Hindi (हिन्दी)' },
  { code: 'en-IN', label: 'English' },
  { code: 'bn-IN', label: 'Bengali (বাংলা)' },
  { code: 'te-IN', label: 'Telugu (తెలుగు)' },
  { code: 'ta-IN', label: 'Tamil (தமிழ்)' },
  { code: 'mr-IN', label: 'Marathi (मराठी)' },
  { code: 'gu-IN', label: 'Gujarati (ગુજરાતી)' },
  { code: 'kn-IN', label: 'Kannada (ಕನ್ನಡ)' },
  { code: 'pa-IN', label: 'Punjabi (ਪੰਜਾਬੀ)' },
  { code: 'ml-IN', label: 'Malayalam (മലയാളം)' },
];

export function ExplanationCard({ explanation, confidence, freightNote }: ExplanationCardProps) {
  const cfg = CONFIDENCE_CONFIG[confidence.level];
  const [isPlaying, setIsPlaying] = useState(false);
  const [isLoadingAudio, setIsLoadingAudio] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  const { selectedLanguage, setSelectedLanguage, getCachedAudio, cacheAudio } = useVoiceStore();

  // Parse explanation into bullet points, filtering out confidence bullet to avoid duplication
  const bullets = explanation
    .split(/(?:\. )|(?:, (?=[A-Z]))|(?:\n)/)
    .map(s => s.trim())
    .filter(s => s.length > 10 && !s.toLowerCase().startsWith('data confidence') && !s.toLowerCase().startsWith('confidence:'));

  const handleToggleVoice = async () => {
    if (isPlaying) {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.currentTime = 0;
      }
      setIsPlaying(false);
      return;
    }

    const speaker = 'ritu';

    // 1. Check frontend Zustand cache first
    const cached = getCachedAudio(explanation, selectedLanguage, speaker);
    if (cached) {
      playAudioPayload(cached.audioBase64, cached.contentType);
      return;
    }

    // 2. Not cached: fetch from Sarvam AI, cache result in in-memory store, and play
    setIsLoadingAudio(true);
    try {
      const res = await synthesizeVoice(explanation, selectedLanguage, speaker);
      const audioBase64 = res.data.audio_base64;
      const contentType = res.data.content_type || 'audio/wav';

      // Save to frontend in-memory cache
      try {
        cacheAudio(explanation, selectedLanguage, speaker, audioBase64, contentType);
      } catch (cacheErr) {
        console.warn('Audio caching warning:', cacheErr);
      }

      await playAudioPayload(audioBase64, contentType);
    } catch (err: any) {
      console.error('Voice playback error:', err);
      toast.error('Voice service unavailable. Reading visual explanation.');
    } finally {
      setIsLoadingAudio(false);
    }
  };

  const playAudioPayload = async (audioBase64: string, contentType: string) => {
    try {
      if (audioRef.current) {
        audioRef.current.pause();
      }

      const audioSrc = `data:${contentType};base64,${audioBase64}`;
      const audio = new Audio(audioSrc);
      audioRef.current = audio;

      audio.onended = () => setIsPlaying(false);
      audio.onerror = () => {
        setIsPlaying(false);
        toast.error('Could not play audio stream.');
      };

      await audio.play();
      setIsPlaying(true);
    } catch (playErr) {
      console.error('Audio play() exception:', playErr);
      setIsPlaying(false);
    }
  };

  return (
    <div
      className="rounded-[14px] border border-[#EBEBEB] dark:border-neutral-800 bg-white dark:bg-neutral-900 p-5 md:p-6 animate-fade-in shadow-sm transition-colors duration-200"
      id="explanation-card"
    >
      <div className="flex items-center justify-between gap-3 mb-4 flex-wrap">
        <h2 className="text-base font-semibold text-[#222222] dark:text-neutral-100">Why this recommendation?</h2>
        
        {/* Voice Controls: Language Selector + Play Button */}
        <div className="flex items-center gap-2.5">
          <Select
            value={selectedLanguage}
            onValueChange={val => {
              if (val) {
                setSelectedLanguage(val);
                if (isPlaying && audioRef.current) {
                  audioRef.current.pause();
                  setIsPlaying(false);
                }
              }
            }}
          >
            <SelectTrigger id="voice-language-select" className="w-[160px]">
              <SelectValue>
                {(val: string) => INDIAN_LANGUAGES.find(l => l.code === val)?.label || val || 'Select Language'}
              </SelectValue>
            </SelectTrigger>
            <SelectContent>
              {INDIAN_LANGUAGES.map(lang => (
                <SelectItem key={lang.code} value={lang.code}>
                  {lang.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          {/* Voice Playback Button (Sarvam AI bulbul:v3 with Frontend Cache) */}
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={handleToggleVoice}
            disabled={isLoadingAudio}
            id="listen-explanation-btn"
          >
            {isLoadingAudio ? (
              <>
                <Loader2 className="animate-spin" />
                <span>Generating…</span>
              </>
            ) : isPlaying ? (
              <>
                <Square className="fill-current" />
                <span>Stop</span>
              </>
            ) : (
              <>
                <Volume2 />
                <span>Listen in Voice</span>
              </>
            )}
          </Button>
        </div>
      </div>

      <ul className="space-y-2.5">
        {bullets.map((point, i) => (
          <li key={i} className="flex items-start gap-2.5">
            <CheckCircle2 className="w-4 h-4 text-[#16803C] dark:text-emerald-500 flex-shrink-0 mt-0.5" />
            <span className="text-sm text-[#3F3F3F] dark:text-neutral-300">{point}{point.endsWith('.') ? '' : '.'}</span>
          </li>
        ))}
      </ul>

      {/* Confidence badge */}
      <div className="mt-5 pt-4 border-t border-[#EBEBEB] dark:border-neutral-800">
        <div className="flex items-center gap-2 flex-wrap">
          <span
            className="text-[11px] font-bold tracking-widest uppercase px-3 py-1 rounded-full"
            style={{ backgroundColor: cfg.bg, color: cfg.color, border: `1px solid ${cfg.border}` }}
          >
            {cfg.label}
          </span>
        </div>
        <p className="text-sm text-[#6A6A6A] dark:text-neutral-400 mt-2">{confidence.reason}</p>
      </div>

      {/* Freight note */}
      <div className="mt-4 flex items-start gap-2 p-3 bg-[#F7F7F7] dark:bg-neutral-800/60 rounded-[8px]">
        <Info className="w-3.5 h-3.5 text-[#929292] dark:text-neutral-400 flex-shrink-0 mt-0.5" />
        <div className="text-xs text-[#6A6A6A] dark:text-neutral-400">
          <span className="font-medium text-[#3F3F3F] dark:text-neutral-200">Demo freight assumption: ₹2.0/quintal/km.</span>
          <span className="hidden sm:inline"> {freightNote || 'Replace with actual local freight rates for production use.'}</span>
        </div>
      </div>
    </div>
  );
}
