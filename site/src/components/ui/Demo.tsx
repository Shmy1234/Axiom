"use client";
import { motion, useReducedMotion } from "motion/react";
import { ArrowRight } from "lucide-react";
import { demo } from "@/app/actions";
export default function Demo({ run }: { run?: string }) {
  const reduced = useReducedMotion();
  return (
    <form action={demo}>
      <input type="hidden" name="run" value={run ?? ""} />
      <motion.button
        className="primary"
        whileHover={reduced ? {} : { y: -2 }}
        whileTap={reduced ? {} : { scale: 0.97 }}
        transition={{ type: "spring", visualDuration: 0.13, bounce: 0.16 }}
      >
        {run ? "Open in demo" : "Try the demo"}
        <ArrowRight size={19} />
      </motion.button>
    </form>
  );
}
