import React from 'react';
import { motion } from 'framer-motion';
import { SourceFilter } from '../types';
import { CommandBox } from './CommandBox';
import { GlowingOrb } from './GlowingOrb';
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
        <div className="mb-5 sm:mb-6">
          <GlowingOrb size={122} />
        </div>

        <div className="mb-6 sm:mb-7 text-center">
          <p className="text-[21px] sm:text-[26px] font-medium leading-tight tracking-[-0.02em] text-[#8E99A8]">
            Assalamu&apos;alaikum,
          </p>
          <h1 className="mt-1 text-[26px] sm:text-[36px] font-bold leading-tight tracking-[-0.03em] text-[#F8FAFC]">
            Ada pertanyaan fikih apa hari ini?
          </h1>
          <p className="mx-auto mt-2.5 max-w-[470px] text-[13.5px] leading-relaxed text-[#8492A6]">
            Tanyakan persoalan ibadah atau muamalah, dijawab berbasis analisis dalil &amp; rujukan otoritatif.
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
      </div>
    </motion.div>
  );
};
