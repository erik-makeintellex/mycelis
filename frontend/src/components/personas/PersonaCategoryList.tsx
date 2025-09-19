interface PersonaCategoryListProps {
  categories: string[];
  selectedCategory: string;
  onSelectCategory: (category: string) => void;
}

export const PersonaCategoryList = ({ categories, selectedCategory, onSelectCategory }: PersonaCategoryListProps) => {
  return (
    <nav className="space-y-2">
      <h2 className="text-lg font-semibold px-2 mb-2">Categories</h2>
      {categories.map(category => (
        <a
          key={category}
          href="#"
          onClick={(e) => {
            e.preventDefault();
            onSelectCategory(category);
          }}
          className={`block p-2 rounded-md text-sm font-medium transition-colors ${
            selectedCategory === category
              ? 'bg-blue-electric text-navy-deep'
              : 'text-text-secondary hover:bg-navy-medium hover:text-text-primary'
          }`}
        >
          {category}
        </a>
      ))}
    </nav>
  );
};