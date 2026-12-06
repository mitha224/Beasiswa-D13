package beasiswa.exception;

/** Exception domain: StorageException. */
public class StorageException extends ScholarshipException {
    public StorageException(String message) {
        super(message);
    }

    public StorageException(String message, Throwable cause) {
        super(message);
        initCause(cause);
    }
}
