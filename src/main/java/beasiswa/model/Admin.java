package beasiswa.model;

import beasiswa.exception.InvalidDataException;

/** Admin / panitia: mengelola program beasiswa dan menjalankan seleksi. */
public class Admin extends Person {
    public Admin(String id, String name, String email) throws InvalidDataException {
        super(id, name, email);
    }

    @Override
    public String getRole() { return "Admin Panitia"; }
}
