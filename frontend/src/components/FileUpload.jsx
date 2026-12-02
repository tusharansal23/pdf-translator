function FileUpload({ file, onFileChange }) {
  function handleDrop(event) {
    event.preventDefault();

    const droppedFile = event.dataTransfer.files[0];

    if (droppedFile) {
      onFileChange(droppedFile);
    }
  }

  function handleDragOver(event) {
    event.preventDefault();
  }

  return (
    <div
      className="upload-area"
      onDrop={handleDrop}
      onDragOver={handleDragOver}
    >
      <input
        type="file"
        id="pdf-upload"
        accept=".pdf,application/pdf"
        hidden
        onChange={(event) => {
          onFileChange(event.target.files[0] || null);
        }}
      />

      <label htmlFor="pdf-upload" className="upload-content">
        <div className="upload-icon">↑</div>

        {file ? (
          <>
            <h3>{file.name}</h3>
            <p>
              {file.size < 1024 * 1024
                ? `${(file.size / 1024).toFixed(1)} KB`
                : `${(file.size / (1024 * 1024)).toFixed(2)} MB`}
            </p>
          </>
        ) : (
          <>
            <h3>Drop your PDF here</h3>
            <p>or click to browse your files</p>
            <span>PDF files only · Maximum size 20 MB</span>
          </>
        )}
      </label>

      {file && (
        <button
          className="remove-file"
          onClick={() => onFileChange(null)}
        >
          Remove file
        </button>
      )}
    </div>
  );
}

export default FileUpload;