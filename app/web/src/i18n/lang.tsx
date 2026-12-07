import { createContext, type ReactNode, useContext, useEffect, useState } from "react";
import { catalogues, type Lang, type MessageKey } from "./messages";

interface LangCtx {
  lang: Lang;
  t: (k: MessageKey) => string;
  toggle: () => void;
}

const Ctx = createContext<LangCtx | null>(null);
const KEY = "almiras-lang";

function initial(): Lang {
  try {
    const v = localStorage.getItem(KEY);
    if (v === "en" || v === "ar") return v;
  } catch {
    /* storage can be blocked; fall back to Arabic */
  }
  return "ar";
}

/** Sets <html lang dir> so the whole page, not just a box, turns right-to-left in Arabic. */
export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<Lang>(initial);
  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    try {
      localStorage.setItem(KEY, lang);
    } catch {
      /* ignore */
    }
  }, [lang]);
  const value: LangCtx = { lang, t: (k) => catalogues[lang][k], toggle: () => setLang((l) => (l === "ar" ? "en" : "ar")) };
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useLang(): LangCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("useLang outside LangProvider");
  return c;
}
