import java.io.FileReader;
import java.io.BufferedReader;
import java.util.ArrayList;
import java.util.List;

public class Calculator {

    // Hardcoded credential (security issue for Phase 6)
    private static final String DB_PASSWORD = "admin123";

    public static int add(int a, int b) {
        return a + b;
    }

    // Null pointer risk: name can be null (Phase 5)
    public static int nameLength(String name) {
        return name.length();
    }

    // Array index error: loop goes one past the end (Phase 5)
    public static int sumArray(int[] values) {
        int total = 0;
        for (int i = 0; i <= values.length; i++) {
            total += values[i];
        }
        return total;
    }

    // Resource leak: reader is never closed (Phase 5)
    public static String readFirstLine(String path) throws Exception {
        BufferedReader reader = new BufferedReader(new FileReader(path));
        return reader.readLine();
    }

    // Possible infinite loop: counter never changes (Phase 5)
    public static void countdown(int n) {
        while (n > 0) {
            System.out.println("Tick");
        }
    }

    // Unsafe SQL built from input (SQL injection, Phase 6)
    public static String buildQuery(String username) {
        return "SELECT * FROM users WHERE name = '" + username + "'";
    }

    public static void main(String[] args) {
        List<Integer> numbers = new ArrayList<>();
        numbers.add(add(2, 3));
        System.out.println("Sum: " + sumArray(new int[]{1, 2, 3}));
        System.out.println("Length: " + nameLength("Siva"));
    }
}