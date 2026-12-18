import { ArrowRight } from "lucide-react";
import { demo } from "@/app/actions";
export default function Demo({ run }: { run?: string }) {
  return (
    <form action={demo}>
      <input type="hidden" name="run" value={run ?? ""} />
      <button className="primary">
        {run ? "Open in demo" : "Try the demo"}
        <ArrowRight size={19} />
      </button>
    </form>
  );
}
