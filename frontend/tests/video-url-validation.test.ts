import { describe, expect, it } from "vitest";
import { validateVideoUrl } from "../src/lib/platforms/validateUrl";

describe("validateVideoUrl", () => {
  it("accepts registered YouTube URL formats", () => {
    expect(validateVideoUrl("https://www.youtube.com/watch?v=abc").valid).toBe(true);
    expect(validateVideoUrl("https://youtu.be/abc").valid).toBe(true);
  });

  it("rejects unregistered hosts and lookalikes", () => {
    expect(validateVideoUrl("https://example.com/video").valid).toBe(false);
    expect(validateVideoUrl("https://youtube.com.example.org/video").valid).toBe(false);
  });

  it("rejects unsafe protocols, embedded credentials, and custom ports", () => {
    expect(validateVideoUrl("file:///etc/passwd").valid).toBe(false);
    expect(validateVideoUrl("https://user:pass@youtube.com/watch?v=abc").valid).toBe(false);
    expect(validateVideoUrl("https://youtube.com:8443/watch?v=abc").valid).toBe(false);
  });

  it("requires a video path", () => {
    expect(validateVideoUrl("https://youtube.com").valid).toBe(false);
  });
});
