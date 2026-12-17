// تطبيق الرفع الجماعي: يتعرف على صور النظارات والعدسات اللاصقة بنموذج Claude.
// المفتاح ANTHROPIC_API_KEY سرّ في Supabase ولا يصل إلى المتصفح أبداً.
// يقبل فقط موظفاً مسجّل الدخول (نفس دخول برنامج الإدارة).
import Anthropic from "npm:@anthropic-ai/sdk";
import { createClient } from "npm:@supabase/supabase-js@2";

const MODEL = "claude-opus-5-5";
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, s = 200) =>
  new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });

type Img = { data: string; media_type?: string };
const imgBlock = (i: Img) => ({
  type: "image" as const,
  source: { type: "base64" as const, media_type: (i.media_type || "image/jpeg") as "image/jpeg", data: i.data },
});

const GROUP_SCHEMA = {
  type: "object",
  properties: {
    groups: {
      type: "array",
      items: {
        type: "object",
        properties: {
          photos: { type: "array", items: { type: "integer" } },
          front: { type: "integer" },
        },
        required: ["photos", "front"],
        additionalProperties: false,
      },
    },
    not_glasses: { type: "array", items: { type: "integer" } },
  },
  required: ["groups", "not_glasses"],
  additionalProperties: false,
};

const ID_SCHEMA = {
  type: "object",
  properties: {
    brand_en: { type: "string" },
    brand_ar: { type: "string" },
    model: { type: "string" },
    lens_mm: { type: "integer" },
    bridge_mm: { type: "integer" },
    temple_mm: { type: "integer" },
    color_ar: { type: "string" },
    gender: { type: "string", enum: ["رجالي", "نسائي", "للجنسين", "أطفال"] },
    shape: { type: "string", enum: ["مربع", "مستطيل", "دائري", "بيضوي", "فراشة", "عين القطة", "طيار", "سداسي"] },
    material: { type: "string", enum: ["بلاستيك", "معدن", "تيتانيوم", "أسيتات", "مختلط"] },
    rim: { type: "string", enum: ["كامل", "نصف إطار", "بدون حواف"] },
    sunglasses: { type: "boolean" },
    kids: { type: "boolean" },
    contact_lens: { type: "boolean" },
    maker: { type: "string" },
    origin_ar: { type: "string" },
    name_ar: { type: "string" },
    duplicate_of: { type: "string" },
    note_ar: { type: "string" },
  },
  required: [
    "brand_en", "brand_ar", "model", "lens_mm", "bridge_mm", "temple_mm", "color_ar", "gender",
    "shape", "material", "rim", "sunglasses", "kids", "contact_lens", "maker", "origin_ar", "name_ar", "duplicate_of", "note_ar",
  ],
  additionalProperties: false,
};

const GROUP_PROMPT = (n: number) => `These ${n} photos (numbered 0 to ${n - 1} in order) were taken in an optical shop to add products to an online store: eyeglass frames or coloured contact lenses.
Usually each physical frame has 2 photos (a front view and a side/temple view), mostly taken one after the other, but some frames may have 1 or 3+ photos and order is not guaranteed.
Group the photos so that each group is ONE physical frame (same model AND same colour). A different colour of the same model is a different group.
Contact lenses: photos may be a model's face/eye close-up wearing coloured lenses, the lens box/packaging, or the lens itself. Group them per lens colour/product (one group = one lens colour), and give as "front" the photo that best shows the eye wearing the lens (else the box). Contact-lens photos are products, never put them in "not_glasses".
For each group give "front": the photo index that best shows the frame from the front (this becomes the main store image).
Put any photo that shows neither glasses nor contact lenses (or is unusable) in "not_glasses". Every index must appear exactly once.`;

const ID_PROMPT = (existing: string) => `These photos show ONE product to be listed in an Iraqi optical store (العين للبصريات): usually ONE eyeglass frame (front and side views), or ONE coloured contact lens product (a model's eye/face wearing the lens, its box, or the lens).

If it is a CONTACT LENS (contact_lens: true): read the box/label if visible. brand_en/brand_ar = lens brand, model = colour name as printed (e.g. "ANGELIC BLUE"), maker = manufacturer company (Latin, as printed, e.g. "Desio"; "" if not visible), origin_ar = country of origin in Arabic (e.g. "Made in Italy" → إيطاليا; "" if not printed, never guess), color_ar = lens colour in Arabic, gender usually نسائي. Set lens_mm/bridge_mm/temple_mm 0, shape "دائري", material "مختلط", rim "بدون حواف", sunglasses false, kids false (these are ignored for lenses). name_ar like "عدسات لاصقة ملونة Angelic Blue أزرق".

If it is an EYEGLASS FRAME (contact_lens: false, maker "", origin_ar ""): read the printed text on the inside of the temple carefully, e.g. "FRED ZGJ008 53□18-137" means brand FRED, model ZGJ008, lens 53 mm, bridge 18 mm, temple 137 mm.
Fill:
- brand_en: brand as printed/logo (Latin). "" if no brand visible.
- brand_ar: the brand written in Arabic letters as Iraqis say it (e.g. Ray-Ban → ريبان, Gucci → غوتشي, Prada → برادا). "" if none.
- model: model code exactly as printed, "" if not readable.
- lens_mm, bridge_mm, temple_mm: numbers from the temple, 0 if not readable. Never guess numbers.
- color_ar: frame colour in Arabic (e.g. أسود، ذهبي، كحلي شفاف، بني هافانا).
- gender: رجالي / نسائي / للجنسين / أطفال from style and size.
- shape, material, rim: best match.
- sunglasses: true only if lenses are tinted sunglasses. kids: true if clearly a children's frame.
- name_ar: short store title like "ريبان Ray-Ban 7056 مستطيل كحلي شفاف" (Arabic brand, Latin brand, model, shape, colour). Without a brand: "إطار مستطيل معدني ذهبي".
- duplicate_of: if this is clearly the SAME product (same brand, same model and same colour; for contact lenses the same colour name) as one in the existing list below, put its id; otherwise "".
- note_ar: one short Arabic note only if something is uncertain (e.g. "رقم الموديل غير واضح"), else "".

Existing store products (id | name | colours | details):
${existing || "(none)"}`;

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "POST only" }, 405);

  // staff only
  const token = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const { data: u, error: ue } = await sb.auth.getUser(token);
  if (ue || !u?.user) return json({ error: "سجّل دخول الكادر أولاً" }, 401);

  // المفتاح: سرّ ANTHROPIC_API_KEY، وإلا من الجدول المحمي app_private_settings (لا يقرؤه إلا الخادم)
  let body: { mode?: string; images?: Img[]; existing?: string; msg?: unknown };
  try { body = await req.json(); } catch { return json({ error: "bad json" }, 400); }
  // تشخيص: صفحة الرفع ترسل مراحلها وأخطاءها هنا حتى نراها في سجلات الدالة
  if (body.mode === "log") {
    console.log("CLIENT " + u.user.email + " " + JSON.stringify(body.msg).slice(0, 1500));
    return json({ ok: true });
  }

  let key = Deno.env.get("ANTHROPIC_API_KEY");
  if (!key) {
    const { data } = await sb.from("app_private_settings").select("value").eq("key", "anthropic_api_key").maybeSingle();
    key = data?.value || "";
  }
  if (!key) return json({ error: "NO_KEY" }, 500);
  const client = new Anthropic({ apiKey: key });

  const imgs = (body.images || []).slice(0, 100);
  if (!imgs.length) return json({ error: "no images" }, 400);

  try {
    const group = body.mode === "group";
    const content: any[] = [];
    imgs.forEach((im, i) => {
      if (group) content.push({ type: "text", text: `Photo ${i}` });
      content.push(imgBlock(im));
    });
    content.push({ type: "text", text: group ? GROUP_PROMPT(imgs.length) : ID_PROMPT(String(body.existing || "").slice(0, 60000)) });

    const r = await client.messages.create({
      model: MODEL,
      max_tokens: 16000,
      output_config: { effort: group ? "medium" : "low", format: { type: "json_schema", schema: group ? GROUP_SCHEMA : ID_SCHEMA } },
      messages: [{ role: "user", content }],
    } as any);
    if (r.stop_reason === "refusal") return json({ error: "رفض النموذج تحليل هذه الصور" }, 422);
    const txt = r.content.filter((b: any) => b.type === "text").map((b: any) => b.text).join("");
    return json({ result: JSON.parse(txt), usage: r.usage });
  } catch (e) {
    const s = (e as any)?.status;
    if (s === 401) return json({ error: "BAD_KEY" }, 500);
    if (s === 429 || s === 529) return json({ error: "BUSY" }, 503);
    if (s === 400 && /credit/i.test(String((e as any)?.message))) return json({ error: "NO_CREDIT" }, 402);
    return json({ error: String((e as any)?.message || e) }, 500);
  }
});
