import { motion } from "framer-motion";

interface Props {
  stageIndex: number;
  health: number; // 0 to 1
}

export function Tree({ stageIndex, health }: Props) {
  const canopy =
    health >= 0.5 ? "#2f5d3a" : health >= 0.35 ? "#8a8236" : "#8b5a2b";
  const trunk = "#6b4f2a";
  const droop = health < 0.35 ? 8 : 0;

  return (
    <svg viewBox="0 0 200 230" className="mx-auto w-full max-w-xs">
      <ellipse cx="100" cy="212" rx="70" ry="9" fill="#c9b99a" opacity="0.5" />
      <motion.g
        key={stageIndex}
        initial={{ scale: 0.6, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 1.2, ease: "easeOut" }}
        style={{ originX: "100px", originY: "210px" }}
      >
        {stageIndex === 0 && (
          <>
            <ellipse cx="100" cy="200" rx="9" ry="6" fill="#7a5a34" />
            <path d="M100 200 q-6 -10 0 -14 q6 4 0 14" fill={canopy} />
          </>
        )}

        {stageIndex === 1 && (
          <>
            <path d={`M100 205 V${170 + droop}`} stroke={trunk} strokeWidth="4" />
            <ellipse cx={86} cy={170 + droop} rx="12" ry="6" fill={canopy} transform={`rotate(-25 86 ${170 + droop})`} />
            <ellipse cx={114} cy={168 + droop} rx="12" ry="6" fill={canopy} transform={`rotate(25 114 ${168 + droop})`} />
          </>
        )}

        {stageIndex >= 2 && (
          <path d="M100 210 V130" stroke={trunk} strokeWidth={stageIndex >= 3 ? 8 : 5} />
        )}
        {stageIndex === 2 && (
          <ellipse cx="100" cy={108 + droop} rx="34" ry="30" fill={canopy} />
        )}
        {stageIndex === 3 && (
          <ellipse cx="100" cy={100 + droop} rx="52" ry="46" fill={canopy} />
        )}
        {stageIndex === 4 && (
          <>
            <ellipse cx="100" cy={82 + droop} rx="70" ry="60" fill={canopy} />
            <ellipse cx="58" cy={112 + droop} rx="36" ry="30" fill={canopy} />
            <ellipse cx="142" cy={112 + droop} rx="36" ry="30" fill={canopy} />
          </>
        )}
      </motion.g>
    </svg>
  );
}