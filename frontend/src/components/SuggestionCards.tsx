import React from 'react';
import { BookOpen, Moon, Scale } from 'lucide-react';

interface SuggestionCardsProps {
  onSelect: (prompt: string) => void;
  disabled?: boolean;
}

const CARDS = [
  {
    id: 'ibadah',
    icon: Moon,
    title: 'Fikih Ibadah',
    prompt: 'Bagaimana hukum sholat dan syarat sahnya dalam Islam?',
  },
  {
    id: 'muamalah',
    icon: Scale,
    title: 'Muamalah & Ekonomi',
    prompt: 'Bagaimana hukum jual beli online dan uang elektronik menurut syariah?',
  },
  {
    id: 'halal',
    icon: BookOpen,
    title: 'Makanan & Kehalalan',
    prompt: 'Bagaimana hukum makan daging babi dan kondisi daruratnya?',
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
            className="group flex flex-col items-start rounded-[16px] border border-white/[0.07] bg-[#101722]/70 p-4 text-left transition-all duration-200 hover:border-[#38BDF8]/35 hover:bg-[#141E2C]/90 active:scale-[0.99] disabled:opacity-50"
          >
            <div className="mb-2 flex items-center gap-2 text-[13px] font-semibold text-[#F1F5F9]">
              <Icon className="h-4 w-4 text-[#38BDF8] transition-transform duration-200 group-hover:scale-110" />
              <span>{card.title}</span>
            </div>
            <p className="text-[12.5px] leading-[1.5] text-[#8E99A8] group-hover:text-[#CBD5E1] transition-colors">
              {card.prompt}
            </p>
          </button>
        );
      })}
    </div>
  );
};
