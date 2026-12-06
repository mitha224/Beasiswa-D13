package beasiswa.model;

import beasiswa.exception.InvalidDataException;

/** Kelas abstrak untuk semua pengguna sistem (Abstraction + Inheritance). */
public abstract class Person {
    private final String id;
    private String name;
    private String email;

    protected Person(String id, String name, String email) throws InvalidDataException {
        if (id == null || id.isBlank()) throw new InvalidDataException("ID tidak boleh kosong");
        this.id = id.trim();
        setName(name);
        setEmail(email);
    }

    /** Peran pengguna; setiap subclass memberi implementasi sendiri (Polymorphism). */
    public abstract String getRole();

    public String getId() { return id; }
    public String getName() { return name; }
    public String getEmail() { return email; }

    public void setName(String name) throws InvalidDataException {
        if (name == null || name.isBlank()) throw new InvalidDataException("Nama tidak boleh kosong");
        this.name = name.trim();
    }

    public void setEmail(String email) throws InvalidDataException {
        if (email == null || !email.matches("^[\\w.+-]+@[\\w-]+(\\.[\\w-]+)+$")) {
            throw new InvalidDataException("Format email tidak valid: " + email);
        }
        this.email = email.trim();
    }

    @Override
    public String toString() { return getRole() + "[" + id + ", " + name + "]"; }
}
