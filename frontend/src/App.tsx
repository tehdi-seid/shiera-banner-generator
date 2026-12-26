import { useEffect, useMemo, useState } from "react";
import {
  ArrowDownToLine,
  ArrowRight,
  Check,
  ImagePlus,
  LoaderCircle,
  UploadCloud,
} from "lucide-react";
import { clearPoster, createPoster, getInvitation } from "./api";
import { ShieraLogo, ShieraMark } from "./components/ShieraLogo";
import type { Invitation, PosterTemplate } from "./types";

const tokenFromPath = () => {
  const match = window.location.pathname.match(/^\/participant\/([^/]+)\/?$/);
  return match?.[1] ?? "";
};

function App() {
  const token = useMemo(tokenFromPath, []);
  const [invitation, setInvitation] = useState<Invitation | null>(null);
  const [name, setName] = useState("");
  const [template, setTemplate] = useState("cinematic");
  const [photo, setPhoto] = useState<File | null>(null);
  const [photoPreview, setPhotoPreview] = useState("");
  const [posterUrl, setPosterUrl] = useState("");
  const [posterToken, setPosterToken] = useState("");
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [downloadedNotice, setDownloadedNotice] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) {
      setError(
        "Your invitation link is missing or invalid. Please open the personal link from your email.",
      );
      setLoading(false);
      return;
    }
    getInvitation(token)
      .then((data) => {
        setInvitation(data);
        setName(data.completed ? "" : data.name || "");
        setPosterUrl("");
        setPosterToken("");
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, [token]);

  useEffect(() => {
    if (!photo) {
      setPhotoPreview("");
      return;
    }
    const url = URL.createObjectURL(photo);
    setPhotoPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [photo]);

  const choosePhoto = (file?: File) => {
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Please choose a JPG, PNG, or WEBP image.");
      return;
    }
    if (file.size > 8 * 1024 * 1024) {
      setError("Your image must be 8 MB or smaller.");
      return;
    }
    setError("");
    setDownloadedNotice(false);
    setPhoto(file);
    setPosterUrl("");
    setPosterToken("");
  };

  const handleGenerate = async () => {
    if (!photo) {
      setError("Please upload your photo first.");
      return;
    }
    if (!name.trim()) {
      setError("Please enter your name.");
      return;
    }
    setGenerating(true);
    setError("");
    setDownloadedNotice(false);
    try {
      const result = await createPoster(token, {
        name: name.trim(),
        template,
        photo,
      });
      setPosterUrl(result.poster_url);
      setPosterToken(result.poster_token);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = async () => {
    if (!posterUrl || downloading) return;
    setDownloading(true);
    setError("");
    try {
      const response = await fetch(posterUrl);
      if (!response.ok) {
        throw new Error("Could not download your poster. Please try again.");
      }
      const blob = await response.blob();
      const objectUrl = URL.createObjectURL(blob);
      const safeName = name
        .trim()
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-|-$/g, "");
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = safeName ? `shiera-poster-${safeName}.png` : "shiera-poster.png";
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);

      if (posterToken) {
        await clearPoster(token, posterToken);
      }
      setPosterUrl("");
      setPosterToken("");
      setDownloadedNotice(true);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not download your poster. Please try again.",
      );
    } finally {
      setDownloading(false);
    }
  };

  if (loading)
    return (
      <main className="center-screen">
        <LoaderCircle className="spin" /> Loading your invitation...
      </main>
    );
  if (error && !invitation)
    return (
      <main className="center-screen">
        <div className="error-card">
          <h1>Invitation unavailable</h1>
          <p>{error}</p>
        </div>
      </main>
    );
  if (!invitation) return null;

  return (
    <main className="page-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Shiera home">
          <ShieraLogo variant="dark" size={45} />
        </a>
        <span className="secure-label">
          <span className="live-dot" /> PERSONAL INVITATION
        </span>
      </header>

      <section className="intro">
        <div className="eyebrow">
          <span /> YOU'RE INVITED
        </div>
        <h1>
          Your moment.
          <br />
          <span>Your poster.</span>
        </h1>
        <p>
          Create a poster that announces you're part of{" "}
          <strong>{invitation.event.name}</strong>. Upload a photo, choose a
          design, and make it yours.
        </p>
      </section>

      <div className="workspace">
        <section className="editor-panel">
          <div className="section-heading">
            <span className="step-number">01</span>
            <div>
              <h2>Your details</h2>
              <p>Tell us how your name should appear.</p>
            </div>
          </div>
          <label className="field-label" htmlFor="participant-name">
            PARTICIPANT NAME
          </label>
          <input
            id="participant-name"
            className="text-input"
            value={name}
            maxLength={120}
            onChange={(e) => setName(e.target.value)}
            placeholder="Enter your full name"
          />

          <div className="section-heading second-heading">
            <span className="step-number">02</span>
            <div>
              <h2>Your photo</h2>
              <p>Choose a clear photo of yourself.</p>
            </div>
          </div>
          <label className="upload-zone" htmlFor="photo-upload">
            {photoPreview ? (
              <img
                src={photoPreview}
                alt="Selected participant"
                className="upload-preview"
              />
            ) : (
              <>
                <span className="upload-icon">
                  <UploadCloud />
                </span>
                <strong>Click to upload your photo</strong>
                <span>JPG, PNG or WEBP · Maximum 8 MB</span>
              </>
            )}
            <input
              id="photo-upload"
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={(e) => choosePhoto(e.target.files?.[0])}
            />
            {photoPreview && (
              <span className="change-photo">Choose a different photo</span>
            )}
          </label>

          <div className="section-heading second-heading">
            <span className="step-number">03</span>
            <div>
              <h2>Choose your design</h2>
              <p>Pick the style that represents you.</p>
            </div>
          </div>
          <div className="template-list">
            {invitation.templates.map((item) => (
              <TemplateOption
                key={item.id}
                item={item}
                selected={template === item.id}
                onSelect={() => {
                  setTemplate(item.id);
                  setPosterUrl("");
                  setPosterToken("");
                  setDownloadedNotice(false);
                }}
              />
            ))}
          </div>

          {error && <div className="inline-error">{error}</div>}
          <button
            className="generate-button"
            onClick={handleGenerate}
            disabled={generating}
          >
            {generating ? (
              <>
                <LoaderCircle className="spin" size={18} /> Creating your
                poster...
              </>
            ) : (
              <>
                Generate my poster <ArrowRight size={18} />
              </>
            )}
          </button>
          <p className="privacy-note">
            Your photo is used to create your poster for this event.
          </p>
        </section>

        <aside className="preview-panel">
          <div className="preview-top">
            <div>
              <span className="preview-kicker">LIVE WORKSPACE</span>
              <h2>Poster preview</h2>
            </div>
            <span className="preview-status">
              {posterUrl ? (
                <>
                  <Check size={13} /> READY
                </>
              ) : (
                "PREVIEW"
              )}
            </span>
          </div>
          <div className={`poster-frame ${template}`}>
            {posterUrl ? (
              <img
                className="final-poster"
                src={posterUrl}
                alt="Your generated Shiera poster"
              />
            ) : (
              <div className="mock-poster">
                {photoPreview ? (
                  <img src={photoPreview} alt="" className="mock-photo" />
                ) : (
                  <div className="mock-placeholder">
                    <ImagePlus size={42} />
                    <span>Your photo will appear here</span>
                  </div>
                )}
                <div className="mock-shade" />
                <div className="mock-tiles" aria-hidden="true">
                  <span className="tile t1" />
                  <span className="tile t2" />
                  <span className="tile t3" />
                  <span className="tile t4" />
                  <span className="tile t5" />
                  <span className="tile t6" />
                </div>
                <div className="mock-header">
                  <ShieraLogo variant="dark" size={26} />
                  <div className="mock-cta">
                    <span>SEE YOU AT</span>
                    <span>THE EVENT!</span>
                  </div>
                </div>
                <div className="mock-name-card-wrap">
                  <div className="mock-ribbon-row">
                    <span className="mock-ribbon">
                      {template === "bold"
                        ? "OFFICIALLY IN"
                        : template === "minimal"
                          ? "SHIERA PARTICIPANT"
                          : "PARTICIPANT"}
                    </span>
                    <span className="mock-ribbon-notch" aria-hidden="true" />
                  </div>
                  <div className="mock-name-card">
                    <strong>{name || "Your Name"}</strong>
                  </div>
                </div>
                <div className="mock-divider" aria-hidden="true" />
                <div className="mock-footer">
                  <ShieraLogo variant="mono-light" size={20} />
                  <div className="mock-footer-meta">
                    <strong>{invitation.event.name.toUpperCase()}</strong>
                    <small>
                      {invitation.event.date} · {invitation.event.location}
                    </small>
                  </div>
                </div>
              </div>
            )}
          </div>
          {posterUrl ? (
            <button
              type="button"
              className="download-button"
              onClick={handleDownload}
              disabled={downloading}
            >
              {downloading ? (
                <>
                  <LoaderCircle className="spin" size={18} /> Downloading...
                </>
              ) : (
                <>
                  <ArrowDownToLine size={18} /> Download your poster
                </>
              )}
            </button>
          ) : downloadedNotice ? (
            <div className="preview-hint">
              <Check size={15} />
              <span>
                Your poster has been downloaded and removed from this invitation.
              </span>
            </div>
          ) : (
            <div className="preview-hint">
              <ShieraMark size={15} />
              <span>
                Your finished poster will appear here after generation.
              </span>
            </div>
          )}
          <p className="preview-caption">
            DESIGNED FOR {invitation.event.name.toUpperCase()}
          </p>
        </aside>
      </div>
      <footer className="footer">
        <span>
          SHIERA™ © 2025 · EMPOWERING THE NEXT GENERATION OF TECH INNOVATORS.
        </span>
        <span>{invitation.event.name}</span>
      </footer>
    </main>
  );
}

function TemplateOption({
  item,
  selected,
  onSelect,
}: {
  item: PosterTemplate;
  selected: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      className={`template-option ${selected ? "selected" : ""}`}
      onClick={onSelect}
    >
      <span className={`template-thumb ${item.id}`}>
        <span />
        <i />
        <b />
      </span>
      <span className="template-info">
        <strong>{item.name}</strong>
        <small>{item.description}</small>
      </span>
      <span className="radio-check">{selected && <Check size={13} />}</span>
    </button>
  );
}

export default App;
