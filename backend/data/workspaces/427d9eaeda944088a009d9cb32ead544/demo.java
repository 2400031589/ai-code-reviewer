import java.util.ArrayList;
import java.util.List;

public class Errors {

    // 1. Incompatible types: int assigned to String
    public static String label(int n) {
        String s = n;
        return s;
    }

    // 2. Cannot find symbol: undefinedVariable is never declared
    public static int doubled(int x) {
        return x * multiplier;
    }

    // 3. Missing return statement: not every path returns a value
    public static int sign(int x) {
        if (x > 0) {
            return 1;
        } else if (x < 0) {
            return -1;
        }
    }

    // 4. Variable might not have been initialized
    public static int average(int[] values) {
        int total;
        for (int v : values) {
            total += v; 
        }
        return total;
    }

    // 5. Unreported checked exception: IOException must be caught or declared
    public static void readConfig() {
        throw new java.io.IOException("config missing");
    }

    // 6. Unreachable statement after return
    public static int unreachable() {
        return 0;
        System.out.println("never runs");
    }

    public static void main(String[] args) {
        List<Integer> numbers = new ArrayList<>();
        numbers.add("hello");
        System.out.println(label(5) + doubled(3) + sign(2));
    }
}