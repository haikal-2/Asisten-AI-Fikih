import React from 'react';
import { BookOpen, Compass, Scale } from 'lucide-react';

interface SuggestionCardsProps {
  onSelect: (prompt: string) => void;
  disabled?: boolean;
}

const CARDS = [
  {
    id: 'ibadah',
    icon: Compass,
    title: 'Ibadah & Perjalanan',
    prompt: 'Bagaimana tata cara jamak qashar saat macet di perjalanan mudik?',
  },
  {
    id: 'muamalah',
    icon: Scale,
    title: 'Muamalah & E-Commerce',
    prompt: 'Bagaimana hukum fitur PayLater dan cashback e-commerce menurut DSN-MUI?',
  },
  {
    id: 'halal',
    icon: BookOpen,
    title: 'Kehalalan Pangan',
    prompt: 'Bagaimana hukum mengonsumsi makanan yang mengandung mirin atau rhum?',
  },
];

export const SuggestionCards: React.FC<SuggestionCardsProps> = ({ onSelect, disabled = false }) => {
  return (
    <div className="mt-4 grid w-full grid-cols-1 gap-3 sm:grid-cols-3">
      {CARDS.map((card) => {
        const Icon = card.icon;
        return (
          <button
            key={card.id}
            type="button"
            disabled={disabled}
            onClick={() => onSelect(card.prompt)}
            className="group flex flex-col items-start rounded-[16px] border border-white/[0.08] bg-[#101722]/75 p-4 text-left transition-all duration-200 hover:border-[#38BDF8]/40 hover:bg-[#141E2C]/92 active:scale-[0.99] disabled:opacity-50"
          >
            <div className="mb-2 flex items-center gap-2 text-[13px] font-semibold text-[#F8FAFC]">
              <Icon className="h-4 w-4 text-[#38BDF8] transition-transform duration-200 group-hover:scale-110" />
              <span>{card.title}</span>
            </div>
            <p className="text-[12.5px] leading-[1.52] text-[#AAB6C6] group-hover:text-[#E2E8F0] transition-colors">
              {card.prompt}
            </p>
          </button>
        );
      })}
    </div>
  );
};
