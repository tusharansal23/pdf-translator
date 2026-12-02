
import { useState, useRef, useEffect } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import pdfjsWorker from "pdfjs-dist/build/pdf.worker.min.mjs?url";
pdfjs.GlobalWorkerOptions.workerSrc = pdfjsWorker;

import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";

import "./PDFViewer.css";

function PDFViewer({
  file,
  title,
  pageNumber,
  setPageNumber,
  scale,
  setScale,
  rotation,
  setRotation,
  scrollTop,
  setScrollTop,
}) {
  const [numPages, setNumPages] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [customZoom, setCustomZoom] = useState("100");
  const [pageSize, setPageSize] = useState(null);
  const [fitMode, setFitMode] = useState(null);

  const viewerRef = useRef(null);
  const documentRef = useRef(null);

  useEffect(() => {
    setCustomZoom(String(Math.round(scale * 100)));
  }, [scale]);

  // Load PDF dimensions
  async function onDocumentLoadSuccess(pdf) {
    setNumPages(pdf.numPages);

    try {
      const page = await pdf.getPage(1);
      const viewport = page.getViewport({ scale: 1 });

      setPageSize({
        width: viewport.width,
        height: viewport.height,
      });
    } catch (error) {
      console.error("Unable to read PDF dimensions:", error);
    }
  }

  // Synchronized scrolling
  function handleScroll(event) {
    setScrollTop(event.currentTarget.scrollTop);
  }

  useEffect(() => {
    const container = documentRef.current;

    if (!container) return;

    if (Math.abs(container.scrollTop - scrollTop) > 1) {
      container.scrollTop = scrollTop;
    }
  }, [scrollTop]);

  // Page navigation
  function previousPage() {
    setPageNumber((page) => Math.max(1, page - 1));
  }

  function nextPage() {
    setPageNumber((page) => Math.min(numPages, page + 1));
  }

  // Zoom
  function zoomIn() {
    setFitMode(null);
    setScale((value) => Math.min(value + 0.1, 3));
  }

  function zoomOut() {
    setFitMode(null);
    setScale((value) => Math.max(value - 0.1, 0.25));
  }

  function applyCustomZoom() {
    const value = Number(customZoom);

    if (!Number.isFinite(value) || value < 25 || value > 300) {
      setCustomZoom(String(Math.round(scale * 100)));
      return;
    }

    setFitMode(null);
    setScale(value / 100);
  }

  // Fit calculations
  function calculateFit(mode) {
    if (!pageSize || !documentRef.current) return;

    const container = documentRef.current;

    const availableWidth = Math.max(
      container.clientWidth - 50,
      100
    );

    const availableHeight = Math.max(
      container.clientHeight - 50,
      100
    );

    const isSideways = rotation % 180 !== 0;

    const effectiveWidth = isSideways
      ? pageSize.height
      : pageSize.width;

    const effectiveHeight = isSideways
      ? pageSize.width
      : pageSize.height;

    const widthScale = availableWidth / effectiveWidth;
    const heightScale = availableHeight / effectiveHeight;

    let newScale =
      mode === "width"
        ? widthScale
        : Math.min(widthScale, heightScale);

    newScale = Math.max(0.25, Math.min(newScale, 3));

    setScale(newScale);
  }

  function fitToWidth() {
    setFitMode("width");
    calculateFit("width");
  }

  function fitToPage() {
    setFitMode("page");
    calculateFit("page");
  }

  // Recalculate fit when viewer dimensions change
  useEffect(() => {
    if (!documentRef.current || !pageSize || !fitMode) return;

    const observer = new ResizeObserver(() => {
      calculateFit(fitMode);
    });

    observer.observe(documentRef.current);

    return () => observer.disconnect();
  }, [pageSize, fitMode, rotation]);

  // Rotation
  function rotateClockwise() {
    setRotation((value) => (value + 90) % 360);
  }

  function rotateCounterClockwise() {
    setRotation((value) => (value - 90 + 360) % 360);
  }

  function resetRotation() {
    setRotation(0);
  }

  // Fullscreen
  async function toggleFullscreen() {
    try {
      if (!document.fullscreenElement) {
        await viewerRef.current?.requestFullscreen();
      } else {
        await document.exitFullscreen();
      }
    } catch (error) {
      console.error("Fullscreen error:", error);
    }
  }

  useEffect(() => {
    function handleFullscreenChange() {
      setIsFullscreen(
        document.fullscreenElement === viewerRef.current
      );
    }

    document.addEventListener(
      "fullscreenchange",
      handleFullscreenChange
    );

    return () => {
      document.removeEventListener(
        "fullscreenchange",
        handleFullscreenChange
      );
    };
  }, []);

  if (!file) {
    return (
      <div className="pdf-empty">
        <span>📄</span>
        <p>No PDF selected</p>
      </div>
    );
  }

  const safePageNumber = Math.min(
    pageNumber,
    numPages || 1
  );

  return (
    <div className="pdf-viewer" ref={viewerRef}>

      {/* Header */}
      <div className="pdf-viewer-header">

        <h3>{title}</h3>

        <div className="pdf-toolbar">

          {/* Zoom Controls */}
          <div className="pdf-control-group">

            <button
              onClick={zoomOut}
              disabled={scale <= 0.25}
              title="Zoom out"
            >
              −
            </button>

            <input
              className="pdf-zoom-input"
              type="number"
              min="25"
              max="300"
              value={customZoom}
              onChange={(e) => setCustomZoom(e.target.value)}
              onBlur={applyCustomZoom}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  applyCustomZoom();
                  e.target.blur();
                }
              }}
            />

            <span>%</span>

            <button
              onClick={zoomIn}
              disabled={scale >= 3}
              title="Zoom in"
            >
              +
            </button>

          </div>

          {/* Fit Controls */}
          <div className="pdf-control-group">

            <button
              className={fitMode === "width" ? "fit-active" : ""}
              onClick={fitToWidth}
            >
              Fit Width
            </button>

            <button
              className={fitMode === "page" ? "fit-active" : ""}
              onClick={fitToPage}
            >
              Fit Page
            </button>

          </div>

          {/* Rotation Controls */}
          <div className="pdf-control-group">

            <button
              onClick={rotateCounterClockwise}
              title="Rotate counterclockwise"
            >
              ↶
            </button>

            <button
              onClick={rotateClockwise}
              title="Rotate clockwise"
            >
              ↻
            </button>

            <button
              onClick={resetRotation}
              title="Reset rotation"
            >
              Reset
            </button>

          </div>

          {/* Fullscreen */}
          <button
            className="fullscreen-button"
            onClick={toggleFullscreen}
          >
            {isFullscreen ? "⛶ Exit" : "⛶ Fullscreen"}
          </button>

        </div>
      </div>

      {/* Viewer Body */}
      <div className="pdf-viewer-body">

        {/* Thumbnails */}
        <aside className="pdf-thumbnail-sidebar">

          <div className="thumbnail-heading">
            Pages
          </div>

          <Document
            file={file}
            loading={<p className="thumbnail-loading">Loading...</p>}
            error={<p className="thumbnail-loading">Error</p>}
          >

            {Array.from({ length: numPages }, (_, index) => {
              const page = index + 1;

              return (
                <button
                  key={page}
                  className={`pdf-thumbnail ${
                    safePageNumber === page ? "active" : ""
                  }`}
                  onClick={() => setPageNumber(page)}
                >
                  <Page
                    pageNumber={page}
                    width={105}
                    rotate={rotation}
                    renderTextLayer={false}
                    renderAnnotationLayer={false}
                  />

                  <span>Page {page}</span>
                </button>
              );
            })}

          </Document>

        </aside>

        {/* Main PDF */}
        <div
          className="pdf-document"
          ref={documentRef}
          onScroll={handleScroll}
        >

          <Document
            file={file}
            onLoadSuccess={onDocumentLoadSuccess}
            loading={<p>Loading PDF...</p>}
            error={<p>Unable to load PDF.</p>}
          >

            <Page
              pageNumber={safePageNumber}
              scale={scale}
              rotate={rotation}
              renderTextLayer
              renderAnnotationLayer
            />

          </Document>

        </div>

      </div>

      {/* Pagination */}
      {numPages > 0 && (
        <div className="pdf-pagination">

          <button
            onClick={previousPage}
            disabled={safePageNumber <= 1}
          >
            Previous
          </button>

          <span>
            Page {safePageNumber} of {numPages}
          </span>

          <button
            onClick={nextPage}
            disabled={safePageNumber >= numPages}
          >
            Next
          </button>

        </div>
      )}

    </div>
  );
}

export default PDFViewer;
