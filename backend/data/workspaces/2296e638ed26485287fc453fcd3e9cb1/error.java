
import java.util.*;

 class BuggyStudentManagement {

    static Scanner sc = new Scanner(System.in);

    static int[] marks = new int[5];
    static String[] names = new String[5];
    static int count = 0;

    public static void addStudent() {
        System.out.print("Enter student name: ");
        names[count] = sc.nextLine();

        System.out.print("Enter marks: ");
        marks[count] = sc.nextInt();

        count++;
        System.out.println("Student added successfully!");
    }

    public static void displayStudents() {
        for (int i = 0; i <= count; i++) {
            System.out.println(names[i] + " : " + marks[i]);
        }
    }

    public static double calculateAverage() {
        int total = 0;

        for (int i = 0; i < count; i++) {
            total += marks[i];
        }

        return total / count;
    }

    public static void searchStudent() {
        System.out.print("Enter name to search: ");
        String search = sc.nextLine();

        for (int i = 0; i <= count; i++) {
            if (names[i] == search) {
                System.out.println("Student found!");
                System.out.println(names[i] + " : " + marks[i]);
                return;
            }
        }

        System.out.println("Student not found!");
    }

    public static void main(String[] args) {

        while (true) {
            System.out.println("\n1. Add Student");
            System.out.println("2. Display Students");
            System.out.println("3. Calculate Average");
            System.out.println("4. Search Student");
            System.out.println("5. Exit");

            System.out.print("Enter choice: ");
            int choice = sc.nextInt();

            switch (choice) {
                case 1:
                    addStudent();
                    break;

                case 2:
                    displayStudents();
                    break;

                case 3:
                    System.out.println("Average: " + calculateAverage());
                    break;

                case 4:
                    searchStudent();
                    break;

                case 5:
                    System.exit(0);

                default:
                    System.out.println("Invalid choice!");
            }
        }
    }
}
