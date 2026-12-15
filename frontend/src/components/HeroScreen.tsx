import React from 'react';
import { motion } from 'framer-motion';
import { SourceFilter } from '../types';
import { CommandBox } from './CommandBox';
import { FikihEmblem } from './FikihEmblem';
import { SuggestionCards } from './SuggestionCards';

interface HeroScreenProps {
  input: string;
  onInputChange: (val: string) => void;
  sourceFilter: SourceFilter;
  onSourceFilterChange: (val: SourceFilter) => void;
  onSend: (overrideText?: string) => void;
  isStreaming: boolean;
}

export const HeroScreen: React.FC<HeroScreenProps> = ({
  input,
  onInputChange,
  sourceFilter,
  onSourceFilterChange,
  onSend,
  isStreaming,
}) => {
  return (
    <motion.div
      key="hero-screen"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -12 }}
      transition={{ duration: 0.28, ease: 'easeOut' }}
      className="flex h-full w-full flex-col items-center overflow-y-auto px-4 py-6 sm:px-6 sm:py-8"
    >
      <div className="my-auto flex w-full max-w-[720px] flex-col items-center">
        <div className="mb-4 sm:mb-5">
          <FikihEmblem size={62} />
        </div>

        <div className="mb-6 text-center">
          <p className="text-[20px] sm:text-[24px] font-medium leading-tight tracking-[-0.02em] text-[#9AA8BA]">
            Assalamu&apos;alaikum,
          </p>
          <h1 className="mt-1 text-[26px] sm:text-[35px] font-bold leading-tight tracking-[-0.03em] text-[#F8FAFC]">
            Ada pertanyaan fikih apa hari ini?
          </h1>
          <p className="mx-auto mt-2.5 max-w-[490px] text-[13.5px] leading-relaxed text-[#9AA8BA]">
            Telusuri hukum ibadah, muamalah, dan kehalalan disertai sitasi kitab klasik, fatwa resmi, dan tafsir.
          </p>
        </div>

        <CommandBox
          value={input}
          onChange={onInputChange}
          sourceFilter={sourceFilter}
          onSourceFilterChange={onSourceFilterChange}
          onSend={() => onSend()}
          isStreaming={isStreaming}
          showTopStrip={true}
        />

        <SuggestionCards onSelect={(prompt) => onSend(prompt)} disabled={isStreaming} />

        <p className="mt-5 max-w-[560px] text-center text-[11.5px] leading-relaxed text-[#8494A7]">
          Jawaban AI bersifat informatif sebagai rujukan awal, bukan fatwa mutlak. Untuk kasus kompleks atau
          keputusan hukum mengikat, tetap konsultasikan dengan ulama atau ustaz.
        </p>
      </div>
    </motion.div>
  );
};
