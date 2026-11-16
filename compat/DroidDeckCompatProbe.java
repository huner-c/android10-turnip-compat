public final class DroidDeckCompatProbe {
    public static void main(String[] args) {
        for (String path : args) {
            System.load(path);
            System.out.println("LOAD_OK " + path);
        }
    }
}
