import { useEffect, useState, type ReactNode } from "react";
import { motion } from "framer-motion";

interface Props {
  title: string;
  initiallyOpen?: boolean;
  children: ReactNode;
}

export function OpenBook({ title, initiallyOpen = false, children }: Props) {
  const [open, setOpen] = useState(initiallyOpen);

  useEffect(() => {
    if (initiallyOpen) return;
    const t = setTimeout(() => setOpen(true), 500);
    return () => clearTimeout(t);
  }, [initiallyOpen]);

  return (
    <div className="relative mx-auto h-[68vh] w-full max-w-md [perspective:1400px]">
      {/* The page underneath the cover */}
      <div className="absolute inset-0 overflow-hidden rounded-r-xl rounded-l-md bg-[#fffaf0] shadow-lg ring-1 ring-gold/30">
        <div className="h-full p-6">{children}</div>
      </div>

      {/* The cover, which swings open from the spine */}
      <motion.div
        className="absolute inset-0 flex origin-left items-center justify-center rounded-r-xl rounded-l-md bg-forest shadow-2xl ring-1 ring-gold/60 [transform-style:preserve-3d]"
        style={{ backfaceVisibility: "hidden" }}
        initial={{ rotateY: initiallyOpen ? -165 : 0 }}
        animate={{ rotateY: open ? -165 : 0 }}
        transition={{ duration: 1.1, ease: [0.22, 1, 0.36, 1] }}
      >
        <div className="px-8 text-center">
          <div className="mb-3 h-px w-16 mx-auto bg-gold/70" />
          <p className="font-serif text-2xl italic text-gold">{title}</p>
          <div className="mt-3 h-px w-16 mx-auto bg-gold/70" />
        </div>
      </motion.div>
    </div>
  );
}